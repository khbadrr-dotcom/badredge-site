#!/usr/bin/env python3
"""Badr Edge live desk: answer chat commands on screen.

Reads the PUBLIC live chat of one YouTube broadcast (no login, no API key, no
quota: the same JSON the YouTube chat pop-out page uses), answers a small set
of commands from our own data, and serves the answer to an OBS browser source
(chat-answer.html) from a local web server on 127.0.0.1.

Nothing is ever posted to YouTube. Viewer text is never shown on screen: only
the command name and a cleaned-up viewer name.

Commands (case-insensitive, first word of the message):
  !levels           drawn levels of the market on screen (or !levels gold / !levels nas)
  !gold  (!xau)     gold price, vs today's open, range so far, nearest drawn level
  !nas   (!nq)      the same for Nasdaq 100
  !next             what the next voice update is and when (in minutes)
  !help (!commands) the list

Usage on the Mac (started by desk-runner at T-2, stopped at desk end):
  python3 chat_commands.py --video <broadcastId> [--port 8765] \
      [--levels ~/Documents/BadrEdgeStream/live-chart/levels.json] \
      [--schedule merged|tokyo] [--log chat-commands.log]
  python3 chat_commands.py --selftest      (no network to YouTube; fake chat)

Python 3.9+, standard library only.
"""
import argparse, datetime as dt, html, json, os, re, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0 Safari/537.36')
LEVELS_URL = ('https://raw.githubusercontent.com/khbadrr-dotcom/badredge-site/'
              'claude/project-thread-0j01j6/stream-desk/levels.json')
SHOW_SEC = 12          # how long one answer card stays up
GAP_SEC = 2            # pause between two cards
USER_COOLDOWN = 60     # one answered command per viewer per minute
MERGE_SEC = 20         # same command again within this many seconds -> "+N others"
QUEUE_MAX = 4

LABELS = [  # key, label (order = top to bottom on the card)
    ('week_high_last', 'Last week high'), ('yday_high', 'Yesterday high'),
    ('week_mid_last', 'Last week 50%'), ('weekly_open', 'Weekly open'),
    ('daily_open', 'Daily open'), ('monthly_open', 'Monthly open'),
    ('yday_low', 'Yesterday low'), ('prev_low', 'Previous day low'),
    ('week_low_last', 'Last week low')]
MK = {'gold': {'name': 'Gold', 'dp': 2, 'unit': '$'},
      'nas': {'name': 'Nasdaq 100', 'dp': 1, 'unit': ' pts'}}
ALIASES = {'!levels': 'levels', '!level': 'levels', '!lvls': 'levels',
           '!gold': 'gold', '!xau': 'gold', '!xauusd': 'gold',
           '!nas': 'nas', '!nq': 'nas', '!nasdaq': 'nas', '!nas100': 'nas',
           '!next': 'next', '!help': 'help', '!commands': 'help'}
BLOCK = re.compile(r'(fuck|shit|bitch|cunt|nigg|fag|porn|sex|scam|http|www|\.com)', re.I)

LOG_PATH = None
def log(*a):
    line = dt.datetime.now(dt.timezone.utc).strftime('%H:%M:%S') + ' ' + ' '.join(str(x) for x in a)
    print(line, flush=True)
    if LOG_PATH:
        with open(LOG_PATH, 'a') as f:
            f.write(line + '\n')

def http_json(url, body=None, timeout=10):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={
        'User-Agent': UA, 'Content-Type': 'application/json', 'Accept-Language': 'en-US,en'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

# ------------------------------------------------------------------ chat reader
class YouTubeChat:
    """Polls the public live chat the way the pop-out chat page does."""
    def __init__(self, video):
        self.video = video
        self.key = self.ver = self.cont = None
        self.seen = set()

    def _boot(self):
        url = 'https://www.youtube.com/live_chat?is_popout=1&v=' + self.video
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en'})
        page = urllib.request.urlopen(req, timeout=15).read().decode('utf-8', 'replace')
        k = re.search(r'"INNERTUBE_API_KEY"\s*:\s*"([^"]+)"', page)
        v = re.search(r'"INNERTUBE_CLIENT_VERSION"\s*:\s*"([^"]+)"', page)
        c = re.search(r'"continuation"\s*:\s*"([^"]+)"', page)
        if not (k and v and c):
            raise RuntimeError('chat page has no continuation (broadcast not live yet or chat off)')
        self.key, self.ver, self.cont = k.group(1), v.group(1), c.group(1)
        log('chat: connected to', self.video)

    def poll(self):
        """Returns (messages, wait_seconds). messages = [(id, author, text)]."""
        if not self.cont:
            self._boot()
        body = {'context': {'client': {'clientName': 'WEB', 'clientVersion': self.ver, 'hl': 'en'}},
                'continuation': self.cont}
        j = http_json('https://www.youtube.com/youtubei/v1/live_chat/get_live_chat?prettyPrint=false&key=' + self.key, body)
        lc = (j.get('continuationContents') or {}).get('liveChatContinuation') or {}
        wait = 5.0
        for c in lc.get('continuations') or []:
            d = c.get('invalidationContinuationData') or c.get('timedContinuationData') or c.get('reloadContinuationData')
            if d and d.get('continuation'):
                self.cont = d['continuation']
                wait = max(1.5, min(10.0, d.get('timeoutMs', 5000) / 1000.0))
                break
        else:
            self.cont = None  # chat ended or broken: re-boot next time
        out = []
        for a in lc.get('actions') or []:
            r = ((a.get('addChatItemAction') or {}).get('item') or {}).get('liveChatTextMessageRenderer')
            if not r or r.get('id') in self.seen:
                continue
            self.seen.add(r.get('id'))
            text = ''.join(x.get('text', '') for x in (r.get('message') or {}).get('runs', []))
            author = (r.get('authorName') or {}).get('simpleText', '')
            out.append((r.get('id'), author, text))
        return out, wait

# ------------------------------------------------------------------ prices
class Prices:
    """Same feeds as the on-air chart (live-chart/chart.html), with the same cal."""
    def __init__(self, levels_src):
        self.levels_src = os.path.expanduser(levels_src)
        self.levels = {}
        self.bars = {'gold': [], 'nas': []}   # [(open_ms, o, h, l, c)] feed prices
        self.lock = threading.Lock()

    def load_levels(self):
        try:
            if self.levels_src.startswith('http'):
                lv = http_json(self.levels_src + '?t=' + str(int(time.time())))
            else:
                lv = json.load(open(self.levels_src))
            with self.lock:
                self.levels = lv
        except Exception as e:
            log('levels: load failed', e)

    def cal(self, m):
        c = (self.levels.get('cal') or {}).get(m)
        if isinstance(c, (int, float)):
            return float(c)
        if isinstance(c, dict):
            return float(c.get('binance' if m == 'gold' else 'hl', 0))
        return 0.0

    def fetch(self):
        since = day_start_ms()
        try:
            rows = http_json('https://fapi.binance.com/fapi/v1/klines?symbol=XAUUSDT&interval=5m&startTime=%d&limit=300' % since)
            g = [(int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in rows]
        except Exception as e:
            log('price gold failed', e); g = None
        try:
            now = int(time.time() * 1000)
            rows = http_json('https://api.hyperliquid.xyz/info', {'type': 'candleSnapshot', 'req': {
                'coin': 'xyz:XYZ100', 'interval': '5m', 'startTime': since, 'endTime': now + 60000}})
            n = [(int(r['t']), float(r['o']), float(r['h']), float(r['l']), float(r['c'])) for r in rows]
        except Exception as e:
            log('price nas failed', e); n = None
        with self.lock:
            if g: self.bars['gold'] = g
            if n: self.bars['nas'] = n

    def snapshot(self, m):
        with self.lock:
            b = list(self.bars[m]); lv = dict(self.levels.get(m) or {})
        if not b:
            return None
        k = self.cal(m)
        return {'last': b[-1][4] + k, 'high': max(x[2] for x in b) + k,
                'low': min(x[3] for x in b) + k, 'levels': lv, 'age_s': time.time() - b[-1][0] / 1000}

def day_start_ms(now=None):
    """OANDA day starts 22:00 UTC (winter)."""
    now = now or dt.datetime.now(dt.timezone.utc)
    s = now.replace(hour=22, minute=0, second=0, microsecond=0)
    if now < s:
        s -= dt.timedelta(days=1)
    return int(s.timestamp() * 1000)

# ------------------------------------------------------------------ schedule
def market_on_screen(schedule, now=None):
    """merged desk (10:30-21:00 Riyadh): gold until 16:00 Riyadh (13:00 UTC); then
    Nasdaq :00/:30 and gold :15/:45, chart switching 30 s before each update.
    tokyo: gold :00/:30, Nasdaq :15/:45."""
    now = now or dt.datetime.now(dt.timezone.utc)
    if schedule == 'merged' and (now.hour, now.minute) < (12, 59):
        return 'gold'
    sec = (now.minute * 60 + now.second + 30) % 1800   # 0..1799, shifted 30 s early
    first_half = sec < 900
    if schedule == 'tokyo':
        return 'gold' if first_half else 'nas'
    return 'nas' if first_half else 'gold'

def next_update(schedule, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    m = (now.minute // 15 + 1) * 15
    t = now.replace(second=0, microsecond=0) + dt.timedelta(minutes=m - now.minute)
    mins = max(1, int(round((t - now).total_seconds() / 60)))
    return market_on_screen(schedule, t + dt.timedelta(seconds=5)), mins

# ------------------------------------------------------------------ answers
def fmt(m, p):
    return f"{p:,.{MK[m]['dp']}f}"

def diff(m, d):
    d = abs(d)
    return (f"${d:,.1f}" if d < 20 else f"${d:,.0f}") if m == 'gold' else f"{d:,.0f} pts"

def answer_market(m, prices):
    s = prices.snapshot(m)
    if not s:
        return None
    lv, p = s['levels'], s['last']
    lines = []
    if lv.get('daily_open'):
        d = p - lv['daily_open']
        lines.append(f"{diff(m, d)} {'above' if d >= 0 else 'below'} today's open")
    rng = s['high'] - s['low']
    typ = lv.get('typical_day')
    lines.append(f"Range so far {diff(m, rng)}" + (f" of a typical {diff(m, typ)}" if typ else ''))
    near = sorted(((abs(v - p), k, v) for k, v in lv.items() if k in dict(LABELS) and k != 'daily_open' and isinstance(v, (int, float))))
    if near:
        _, k, v = near[0]
        lines.append(f"Nearest drawn level: {dict(LABELS)[k]} {fmt(m, v)}, {diff(m, v - p)} {'above' if v > p else 'below'}")
    return {'title': f"{MK[m]['name']} {fmt(m, p)}", 'lines': lines, 'market': m}

def answer_levels(m, prices):
    s = prices.snapshot(m)
    lv = (s or {}).get('levels') or prices.levels.get(m) or {}
    p = (s or {}).get('last')
    rows = []
    for k, lab in LABELS:
        v = lv.get(k)
        if isinstance(v, (int, float)):
            rows.append([lab, fmt(m, v)])
    rows.sort(key=lambda r: -float(r[1].replace(',', '')))
    if p is not None:  # mark where price sits
        i = next((i for i, r in enumerate(rows) if float(r[1].replace(',', '')) < p), len(rows))
        rows.insert(i, ['Price now', fmt(m, p), 'now'])
    other = 'nas' if m == 'gold' else 'gold'
    return {'title': f"{MK[m]['name']} drawn levels", 'rows': rows, 'market': m,
            'foot': f"Type !levels {other} for {MK[other]['name']}"}

def answer_next(schedule):
    m, mins = next_update(schedule)
    return {'title': 'Next voice update', 'lines': [f"{MK[m]['name']} update in {mins} min"], 'market': m}

def answer_help():
    return {'title': 'Chat commands', 'lines': ['!gold   price and nearest level', '!nas   the same for Nasdaq 100',
            '!levels   all drawn levels', '!next   next voice update'], 'market': ''}

def clean_name(a):
    a = re.sub(r'^@', '', a or '')
    a = re.sub(r'[^A-Za-z0-9 _.\-]', '', a).strip()[:18]
    if not a or BLOCK.search(a):
        return 'a viewer'
    return '@' + a

def parse(text):
    t = (text or '').strip().lower().split()
    if not t or t[0] not in ALIASES:
        return None, None
    cmd = ALIASES[t[0]]
    arg = None
    if cmd == 'levels' and len(t) > 1:
        arg = {'gold': 'gold', 'xau': 'gold', 'nas': 'nas', 'nq': 'nas', 'nasdaq': 'nas'}.get(t[1])
    return cmd, arg

# ------------------------------------------------------------------ queue + server
class Board:
    def __init__(self):
        self.lock = threading.Lock()
        self.queue = []        # [{key, cmd, arg, names:[...], t}]
        self.current = None    # dict served to the overlay
        self.until = 0
        self.last_user = {}
        self.seq = 0

    def offer(self, author, cmd, arg):
        now = time.time()
        name = clean_name(author)
        with self.lock:
            if now - self.last_user.get(author, 0) < USER_COOLDOWN:
                return 'cooldown'
            self.last_user[author] = now
            key = (cmd, arg)
            for q in self.queue:
                if q['key'] == key and now - q['t'] < MERGE_SEC:
                    q['names'].append(name); return 'merged'
            if self.current and self.current.get('_key') == key and now < self.until:
                self.current['asked_more'] = self.current.get('asked_more', 0) + 1
                return 'merged-live'
            if len(self.queue) >= QUEUE_MAX:
                return 'full'
            self.queue.append({'key': key, 'cmd': cmd, 'arg': arg, 'names': [name], 't': now})
            return 'queued'

    def tick(self, build):
        now = time.time()
        with self.lock:
            if self.current and now >= self.until:
                self.current = None
                self.until = now + GAP_SEC  # small gap before the next one
                return
            if self.current or now < self.until or not self.queue:
                return
            q = self.queue.pop(0)
        card = build(q['cmd'], q['arg'])
        if not card:
            return
        self.seq += 1
        card.update({'id': self.seq, 'asked_by': q['names'][0], 'asked_more': len(q['names']) - 1,
                     'cmd': '!' + q['cmd'] + (' ' + q['arg'] if q['arg'] else ''), 'show_sec': SHOW_SEC, '_key': q['key']})
        with self.lock:
            self.current, self.until = card, time.time() + SHOW_SEC
        log('show', card['cmd'], 'for', card['asked_by'], '+%d' % card['asked_more'])

    def served(self):
        with self.lock:
            c = dict(self.current) if self.current else None
        if c:
            c.pop('_key', None)
            c['left_sec'] = max(0, round(self.until - time.time(), 1))
        return {'card': c, 'server_time': time.time()}

def serve(board, port, html_path):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            if self.path.startswith('/answer.json'):
                b = json.dumps(board.served()).encode(); ctype = 'application/json'
            elif self.path.startswith('/chat-answer.html') or self.path == '/':
                b = open(html_path, 'rb').read(); ctype = 'text/html; charset=utf-8'
            else:
                self.send_response(404); self.end_headers(); return
            self.send_response(200)
            self.send_header('Content-Type', ctype)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers(); self.wfile.write(b)
    srv = ThreadingHTTPServer(('127.0.0.1', port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    log('overlay at http://127.0.0.1:%d/chat-answer.html' % port)
    return srv

# ------------------------------------------------------------------ main
def run(args, chat=None, prices=None, stop_after=None):
    board = Board()
    prices = prices or Prices(args.levels)
    here = os.path.dirname(os.path.abspath(__file__))
    serve(board, args.port, os.path.join(here, 'chat-answer.html'))

    def build(cmd, arg):
        if cmd in ('gold', 'nas'):
            return answer_market(cmd, prices)
        if cmd == 'levels':
            return answer_levels(arg or market_on_screen(args.schedule), prices)
        if cmd == 'next':
            return answer_next(args.schedule)
        return answer_help()

    def price_loop():
        n = 0
        while True:
            if n % 10 == 0: prices.load_levels()   # every ~5 min
            prices.fetch(); n += 1; time.sleep(30)
    if not args.selftest:
        threading.Thread(target=price_loop, daemon=True).start()

    def tick_loop():
        while True:
            board.tick(build); time.sleep(0.5)
    threading.Thread(target=tick_loop, daemon=True).start()

    chat = chat or YouTubeChat(args.video)
    t0, fails = time.time(), 0
    while stop_after is None or time.time() - t0 < stop_after:
        try:
            msgs, wait = chat.poll(); fails = 0
        except Exception as e:
            fails += 1; wait = min(60, 5 * fails)
            log('chat poll failed (%d):' % fails, e); msgs = []
        for _id, author, text in msgs:
            cmd, arg = parse(text)
            if cmd:
                log('cmd', cmd, arg or '', 'from', clean_name(author), '->', board.offer(author, cmd, arg))
        time.sleep(wait)
    return board

class FakeChat:
    def __init__(self, script): self.script = list(script)
    def poll(self):
        return ([self.script.pop(0)] if self.script else []), 1.0

class FakePrices(Prices):
    def __init__(self, lv):
        super().__init__('none'); self.levels = lv
        t = day_start_ms()
        self.bars = {'gold': [(t, 3600, 3640, 3590, 3600.6)], 'nas': [(t, 27900, 28010, 27800, 27950.4)]}

def selftest(args):
    lv = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'selftest-levels.json')))
    chat = FakeChat([('1', 'Trader Joe', '!gold'), ('2', 'x', 'hello'), ('3', 'Ann', '!GOLD'),
                     ('4', 'Ann', '!nas'), ('5', 'Bob 🚀', '!levels nas'), ('6', 'sexybot', '!help'),
                     ('7', 'Cy', '!next'), ('8', 'Dee', '!levels')])
    global SHOW_SEC, GAP_SEC
    SHOW_SEC, GAP_SEC = 1, 0.2
    p = FakePrices(lv)
    for c in ('gold', 'nas'):
        print(json.dumps(answer_market(c, p), indent=1))
    print(json.dumps(answer_levels('gold', p), indent=1))
    print(json.dumps(answer_help()))
    for h in (11, 13, 14, 17):
        for mm in (0, 14, 15, 29, 30, 44, 45, 59):
            t = dt.datetime(2026, 12, 28, h, mm, 40, tzinfo=dt.timezone.utc)
            print(h, mm, 'merged', market_on_screen('merged', t), 'tokyo', market_on_screen('tokyo', t), next_update('merged', t))
    b = run(args, chat=chat, prices=p, stop_after=10)
    with urllib.request.urlopen('http://127.0.0.1:%d/chat-answer.html' % args.port) as r:
        print('html served', len(r.read()))
    print('final', json.dumps(b.served()))

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--video'); ap.add_argument('--port', type=int, default=8765)
    ap.add_argument('--levels', default=LEVELS_URL)
    ap.add_argument('--schedule', default='merged', choices=['merged', 'tokyo'])
    ap.add_argument('--log'); ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    LOG_PATH = a.log
    if a.selftest:
        selftest(a)
    else:
        if not a.video:
            ap.error('--video is required')
        run(a)
