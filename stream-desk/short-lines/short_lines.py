#!/usr/bin/env python3
"""Badr Edge live desk: 5-minute short voice lines (test, approved by Khaled 24 Dec 2026).

Between the existing 15-minute updates (which stay unchanged) this makes one short
spoken line (15-20 s, ~40-55 words) at :05 :10 :20 :25 :35 :40 :50 :55 for the market
on screen: price against today's open, the nearest drawn level and the range so far.
No chime or beep: the clip is voice only (Khaled 24 Dec).

Prices and levels: the same feeds, calibration and levels.json as the on-air chart and
chat_commands.py (imported from the same folder).

  python3 short_lines.py --selftest                 # print sample lines, no network, no TTS
  python3 short_lines.py --dry-run --schedule merged  # live prices, print the next line only
  python3 short_lines.py --make HHMM --schedule merged --out DIR
        # live prices -> text -> ElevenLabs (env ELEVENLABS_API_KEY) -> DIR/short-<date>-HHMM.mp3 + .txt
Playback is wired into the Mac's update-watcher by the build step (see SHORT-LINES.md).
Python 3.9+, standard library only.
"""
import argparse, datetime as dt, json, os, random, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_commands as cc  # noqa: E402

VOICE_ID = 'olzFwA1WDskFsHFnKrst'      # Khaled's clone, same as the 15-min updates
MODEL_ID = 'eleven_v4'
SETTINGS = {'stability': 0.4, 'similarity_boost': 1.0}
SHORT_MINUTES = (5, 10, 20, 25, 35, 40, 50, 55)

SPOKEN = dict(cc.LABELS)
SPOKEN.update({'prev_low': 'previous day low', 'yday_high': "yesterday's high",
               'yday_low': "yesterday's low", 'week_high_last': "last week's high",
               'week_low_last': "last week's low", 'week_mid_last': "last week's midpoint",
               'weekly_open': 'weekly open', 'monthly_open': 'monthly open',
               'yday_vah': "yesterday's value area high", 'yday_val': "yesterday's value area low",
               'yday_poc': "yesterday's point of control"})


def say_price(m, p):
    """Gold: whole dollars ("3,608"). Nasdaq: last three digits, as the desk rule says."""
    if m == 'gold':
        return f"{p:,.0f}"
    return f"{int(round(p)) % 1000:03d}"


def say_diff(m, d):
    d = abs(d)
    if m == 'gold':
        if d < 1:
            return 'less than a dollar'
        n = int(round(d))
        return f"{n} dollar" + ('' if n == 1 else 's')
    n = int(round(d))
    return f"{n} point" + ('' if n == 1 else 's')


def facts(m, snap):
    lv, p = snap['levels'], snap['last']
    out = {'m': m, 'name': 'gold' if m == 'gold' else 'Nasdaq', 'p': p, 'price': say_price(m, p)}
    if isinstance(lv.get('daily_open'), (int, float)):
        d = p - lv['daily_open']
        out['open_d'] = d
        out['open_txt'] = f"{say_diff(m, d)} {'above' if d >= 0 else 'below'} today's open"
    near = sorted((abs(v - p), k, v) for k, v in lv.items()
                  if k in SPOKEN and k != 'daily_open' and isinstance(v, (int, float)))
    if near:
        _, k, v = near[0]
        lab = SPOKEN[k]
        out['lvl'] = lab if "'s " in lab else 'the ' + lab
        out['lvl_price'] = say_price(m, v)
        out['lvl_d'] = say_diff(m, v - p)
        out['lvl_side'] = 'above' if v > p else 'below'
    rng = snap['high'] - snap['low']
    out['rng'] = say_diff(m, rng)
    typ = lv.get('typical_day')
    if typ:
        out['typ'] = say_diff(m, typ)
        out['rng_pct'] = int(round(100 * rng / typ))
    return out


# Several shapes so the lines don't sound the same every five minutes.
def compose(f, mins_to_update, rnd):
    name, Name = f['name'], f['name'][0].upper() + f['name'][1:]
    parts = []
    opener = rnd.choice([f"Quick {name} check.", f"{Name}, quick look.", f"A short {name} note.",
                         f"Checking in on {name}."])
    parts.append(opener)
    if 'open_txt' in f:
        parts.append(rnd.choice([f"Price is {f['price']}, {f['open_txt']}.",
                                 f"{Name} is at {f['price']} now, {f['open_txt']}."]))
    else:
        parts.append(f"{Name} is at {f['price']} now.")
    if 'lvl' in f:
        parts.append(rnd.choice([
            f"The nearest line on the chart is {f['lvl']} at {f['lvl_price']}, {f['lvl_d']} {f['lvl_side']}.",
            f"Closest drawn level: {f['lvl']}, {f['lvl_d']} {f['lvl_side']} at {f['lvl_price']}.",
            f"Watch {f['lvl']} at {f['lvl_price']}. It sits {f['lvl_d']} {f['lvl_side']} price."]))
    if 'typ' in f:
        if f['rng_pct'] >= 100:
            parts.append(f"The range today is already {f['rng']}, more than a typical day's {f['typ']}.")
        else:
            parts.append(rnd.choice([
                f"The day has moved {f['rng']} so far, out of a typical {f['typ']}.",
                f"Range so far {f['rng']}, about {f['rng_pct']} percent of a normal day."]))
    unit = 'minute' if mins_to_update == 1 else 'minutes'
    parts.append(rnd.choice([f"Full update in {mins_to_update} {unit}.",
                             f"The full {name} update is {mins_to_update} {unit} away.",
                             f"More in the full update, {mins_to_update} {unit} from now."]))
    return ' '.join(parts)


def slot_time(hhmm, today=None):
    """HHMM is Riyadh time (UTC+3). Returns the UTC datetime of that slot today."""
    today = today or dt.datetime.now(dt.timezone.utc)
    h, mi = int(hhmm[:2]), int(hhmm[2:])
    t = today.replace(hour=(h - 3) % 24, minute=mi, second=0, microsecond=0)
    return t


LAST_SHORT_UTC = {'merged': (17, 45), 'tokyo': (1, 45)}   # no short line after the last full update


def make_text(prices, schedule, at_utc, seed=None):
    if (at_utc.hour, at_utc.minute) > LAST_SHORT_UTC[schedule] and (at_utc.hour, at_utc.minute) < (22, 0):
        return None, None
    m = cc.market_on_screen(schedule, at_utc + dt.timedelta(seconds=5))
    snap = prices.snapshot(m)
    if not snap or snap['age_s'] > 900:
        return m, None   # stale or no data: skip this slot rather than say a wrong price
    nm, mins = cc.next_update(schedule, at_utc + dt.timedelta(seconds=5))
    rnd = random.Random(seed if seed is not None else at_utc.isoformat())
    return m, compose(facts(m, snap), mins, rnd)


def tts(text, path):
    key = os.environ.get('ELEVENLABS_API_KEY')
    if not key:
        raise SystemExit('ELEVENLABS_API_KEY not set')
    req = urllib.request.Request(
        f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_192',
        data=json.dumps({'text': text, 'model_id': MODEL_ID, 'voice_settings': SETTINGS}).encode(),
        headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
    with urllib.request.urlopen(req, timeout=60) as r, open(path, 'wb') as f:
        f.write(r.read())


def selftest():
    lv = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'selftest-levels.json')))
    p = cc.Prices('unused'); p.levels = lv
    now_ms = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    p.bars = {'gold': [(now_ms - 600000, 3618, 3626, 3609.5, 3611.2), (now_ms, 3611.2, 3614, 3610, 3613.4)],
              'nas': [(now_ms - 600000, 27911, 27990, 27880, 27950), (now_ms, 27950, 27970, 27930, 27941)]}
    base = dt.datetime(2026, 12, 29, 0, 0, tzinfo=dt.timezone.utc)
    worst = 0
    for sched, hhmms in (('merged', ['1035', '1110', '1505', '1605', '1620', '2055']), ('tokyo', ['0305', '0320'])):
        for h in hhmms:
            at = slot_time(h, base)
            m, txt = make_text(p, sched, at, seed=h)
            if txt is None:
                print(f"{sched} {h} skipped (after last full update)"); continue
            words = len(txt.split())
            worst = max(worst, words)
            print(f"{sched} {h} [{m}] {words} words, {len(txt)} chars: {txt}")
    assert worst <= 60, 'line too long for 20 s'
    print('selftest ok')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--make', metavar='HHMM')
    ap.add_argument('--schedule', default='merged', choices=['merged', 'tokyo'])
    ap.add_argument('--levels', default=cc.LEVELS_URL)
    ap.add_argument('--out', default=os.path.expanduser('~/Documents/BadrEdgeStream/short-lines'))
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    prices = cc.Prices(a.levels); prices.load_levels(); prices.fetch()
    now = dt.datetime.now(dt.timezone.utc)
    if a.make:
        at = slot_time(a.make, now)
    else:
        nxt = next(mm for mm in SHORT_MINUTES + (65,) if mm > now.minute)
        at = now.replace(second=0, microsecond=0) + dt.timedelta(minutes=nxt - now.minute)
    m, txt = make_text(prices, a.schedule, at)
    if txt is None:
        print('SKIP (after last full update, or stale/missing price)'); return
    print(f"[{m}] {txt}")
    if a.make and not a.dry_run:
        os.makedirs(a.out, exist_ok=True)
        stem = os.path.join(a.out, f"short-{now:%Y%m%d}-{a.make}")
        open(stem + '.txt', 'w').write(txt)
        tts(txt, stem + '.mp3')
        print(stem + '.mp3')


if __name__ == '__main__':
    main()
