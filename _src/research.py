"""Research section of badredge.com: method, backtested strategies, lessons, under observation.

Imported by build.py. Content rules (from Khaled, 2026-11-12):
1. Never claim a profitable or validated strategy. Every result carries a status label.
2. Results are after costs (fees + slippage). Optimised picks are always labelled in-sample.
3. No performance promises, no signals. Not-financial-advice note on every page.
4. Publish rules, method and findings only. No raw market data (licence forbids redistribution).
"""

import json
import re
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

import tracker
import studies
from viz import hbars, paired, split_bar, stepper, timeline, pipeline, gauge

RESEARCH_UPDATED = "12 November 2026"

STATUS = {
    "no-edge": ("Research · requires forward testing", "st-exp"),
    "exploratory": ("Research · requires forward testing", "st-exp"),
    "unsuitable": ("Research · requires forward testing", "st-exp"),
    "observe": ("Research · in forward testing", "st-obs"),
}

COST_NOTE = ("All dollar figures are hypothetical backtest results for one contract, after exchange and broker fees and "
             "one tick of slippage on each side of every market or stop order. They describe the past under stated "
             "assumptions and do not predict future results.")

NFA = ("Research notes for education only. Not financial advice, not a recommendation and not a signal. "
       "No strategy on this site has passed final validation. Futures trading involves substantial risk of loss.")


# Last year's picks (Khaled's write-up, Nov 2026). 1 micro, after fees and slippage, GMT+3 sessions.
# Last year = the in-sample range of the tracker trade files (see LAST_YEAR below).
# Replay = same frozen settings on Oct 2021 to 21 Oct 2025 (MHG from May 2022).
SHOW_REPLAY = False
PICKS = [
    # name, market, chart, family slug, trades, win%, pf, net, maxdd, replay net, replay win%, replay pf
    ("MGC ORB Imbalance", "Micro Gold", "5m", "orb-imbalance", 323, 70.6, 2.20, 7403, 714, -4666, 52.4, 0.71),
    ("MES ORB Imbalance", "Micro S&amp;P 500", "5m", "orb-imbalance", 76, 71.1, 2.34, 821, 180, 77, 58.3, 1.02),
    ("MYM ORB Break &amp; Hold", "Micro Dow", "5m", "orb-break-and-hold", 245, 70.6, 1.80, 2660, 415, -1812, 64.0, 0.89),
    ("MYM ORB Imbalance", "Micro Dow", "15m", "orb-imbalance", 122, 79.5, 2.99, 1844, 175, -2074, 53.0, 0.80),
    ("MGC ORB Two-Window", "Micro Gold", "1m", "orb-two-window", 152, 80.3, 3.13, 9517, 952, -374, 66.1, 0.98),
    ("SIL ORB Two-Window", "Micro Silver", "1m", "orb-two-window", 145, 90.3, 4.47, 21156, 883, -2657, 74.7, 0.86),
    ("PL ORB Two-Window", "Platinum", "1m", "orb-two-window", 79, 88.6, 11.41, 13839, 584, -967, 67.7, 0.96),
    ("M2K ORB Two-Window", "Micro Russell 2000", "1m", "orb-two-window", 78, 94.9, 8.24, 1082, 53, -1006, 62.4, 0.59),
    ("MCL ORB Two-Window", "Micro WTI Crude", "1m", "orb-two-window", 151, 83.4, 4.35, 2645, 184, -2210, 66.3, 0.75),
    ("MHG IB Multi-Session", "Micro Copper", "1m", "initial-balance", 375, 50.7, 1.59, 7156, 796, -7611, 41.1, 0.83),
    ("M6E IB Multi-Session", "Micro EUR/USD", "1m", "initial-balance", 137, 73.7, 2.13, 1102, 168, -1064, 56.0, 0.88),
    ("MYM Nightly Rule", "Micro Dow", "1m", "nightly-drift", 240, 77.1, 1.15, 1338, 1228, 4509, 76.7, 1.15),
    ("MNQ Index Book B3", "Micro Nasdaq", "1m", "index-book", 43, 67.4, 1.79, 1182, 520, 5627, 75.1, 1.87),
    ("MYM Index Book B3", "Micro Dow", "1m", "index-book", 32, 75.0, 1.79, 297, 208, 1600, 74.3, 1.94),
    ("SIL Exhaustion Fade", "Micro Silver", "15m", "metals-stretch", 128, 92.2, 2.37, 14419, 2495, 0, 0.0, 0.0),
    ("MGC RSI3 NY Short", "Micro Gold", "15m", "metals-stretch", 159, 91.8, 2.47, 3411, 618, 0, 0.0, 0.0),
    ("MNQ ORB Overnight Bias", "Micro Nasdaq", "15m", "orb-overnight-bias", 97, 52.6, 1.43, 3961, 1278, 0, 0.0, 0.0),
    ("MES ORB Overnight Bias", "Micro S&amp;P 500", "15m", "orb-overnight-bias", 94, 55.3, 1.41, 1697, 603, 0, 0.0, 0.0),
    ("MNQ Kernel Band Momentum", "Micro Nasdaq", "15m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MYM Session Opening Range", "Micro Dow", "5m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("M2K Session Opening Range", "Micro Russell 2000", "5m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MNQ Opening Drive", "Micro Nasdaq", "15m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MNQ Last Hour Momentum", "Micro Nasdaq", "5m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MNQ London to New York Handoff", "Micro Nasdaq", "5m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("PL London to New York Handoff", "Platinum", "5m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MNQ Noise Area Momentum", "Micro Nasdaq", "30m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MES Noise Area Momentum", "Micro S&amp;P 500", "30m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MNQ Opening Gap", "Micro Nasdaq", "5m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MNQ Previous Day High Low Sweep", "Micro Nasdaq", "15m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MES Previous Day High Low Sweep", "Micro S&amp;P 500", "15m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("M2K Daily Range Exhaustion", "Micro Russell 2000", "15m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("MNQ Two-Period RSI Pullback", "Micro Nasdaq", "15m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
    ("PL Two-Period RSI Pullback", "Platinum", "15m", "study-candidates", 0, 0.0, 0.0, 0, 0, 0, 0.0, 0.0),
]
PICKS_TOTAL = (2773, 75.5, 2.61, 89458, 1549, -31794, 34196)


def _stats(days):
    """Trades, win %, profit factor, net and max drawdown (daily closes) from tracker day rows."""
    eq = pk = mdd = gw = gl = 0.0
    n = w = 0
    for _, pnl, tr, wins, win_usd, loss_usd in days:
        eq += pnl; pk = max(pk, eq); mdd = min(mdd, eq - pk)
        n += tr; w += wins; gw += win_usd; gl += loss_usd
    return n, round(100 * w / n, 1), round(gw / gl, 2), round(eq), round(-mdd)


def _record(strats):
    """Whole record per day: in-sample year, tuning weeks and forward data, the same rows the tracker ledger uses."""
    by_day = {}
    for st in strats:
        for d in st["days"]:
            if True:
                a = by_day.setdefault(d[0], [d[0], 0.0, 0, 0, 0.0, 0.0])
                for i in range(1, 6):
                    a[i] += d[i]
    return [by_day[k] for k in sorted(by_day)]


# One source: every published figure is recomputed from the tracker's trade files (whole record, same as the ledger cards),
# so the family cards, the table and the tracker can never disagree. The typed figures above are only a fallback.
_BY_NAME = {x["name"]: x for x in tracker.STRATS}
PICKS = [p[:4] + _stats(_record([_BY_NAME[p[0].replace("&amp;", "&")]])) + p[9:] for p in PICKS]
PICKS_TOTAL = _stats(_record(tracker.STRATS)) + PICKS_TOTAL[5:]
LAST_YEAR = tracker.IN_WIN.replace(" – ", " to ")
RECORD = tracker.ALL_WIN.replace(" – ", " to ")
PICKS_NOTE = (f"The record runs {RECORD}, the same rows as the tracker cards: the in-sample year {LAST_YEAR}, where these settings were picked, "
              "then forward data from 22 Oct 2026 on unchanged settings (strategies added later also carry their tuning weeks). "
              "Most of it is in-sample: the best of a very large search, flattered by that search. "
              "Drawdown is measured on daily closes. "
              "None of these strategies is validated. Each one requires forward testing before any real-money use.")


def _ratios(strats):
    """Annualised Sharpe and Sortino from daily net over the whole record, every weekday counted (no-trade days = 0), no risk-free rate."""
    import datetime as _dt, math
    a = _dt.date.fromisoformat(tracker.DATA["from"]); b = _dt.date.fromisoformat(tracker.DATA["to"])
    days = [(a + _dt.timedelta(i)).isoformat() for i in range((b - a).days + 1) if (a + _dt.timedelta(i)).weekday() < 5]
    pnl = dict.fromkeys(days, 0.0)
    for st in strats:
        for d in st["days"]:
            if d[0] in pnl:
                pnl[d[0]] += d[1]
    r = list(pnl.values()); n = len(r); m = sum(r) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in r) / (n - 1))
    dn = math.sqrt(sum(min(x, 0) ** 2 for x in r) / n)
    k = math.sqrt(252)
    return round(m / sd * k, 2) if sd else 0.0, round(m / dn * k, 2) if dn else 0.0

RATIO_NOTE = ("Sharpe and Sortino are annualised from daily net after costs over every weekday of the record (days without a trade count as zero), with no risk-free rate. "
              "Most of the record is in-sample, so expect them to be lower on new data. They are left out of the combined row, where stacking selected strategies would inflate them further.")


def _usd(v):
    return ("+" if v >= 0 else "&minus;") + f"${abs(v):,}"


def picks_table(slug=None):
    rows = [p for p in PICKS if slug is None or p[3] == slug]
    rep_h = "<th>2021&ndash;25 replay: net</th><th>Win rate</th><th>PF</th>" if SHOW_REPLAY else ""
    head = f"<thead><tr><th>Strategy</th><th>Chart</th><th>Trades</th><th>Win rate</th><th>Profit factor</th><th>Net</th><th>Max DD</th>{rep_h}</tr></thead>"
    body = ""
    for n, mk, ch, sl, t, w, pf, net, dd, rn, rw, rpf in rows:
        rep = f"<td>{_usd(rn)}</td><td>{rw:.1f}%</td><td>{rpf:.2f}</td>" if SHOW_REPLAY else ""
        body += f'<tr><td><a href="/research/backtested/{sl}/">{n}</a><small>{mk}</small></td><td>{ch}</td><td>{t:,}</td><td>{w:.1f}%</td><td>{pf:.2f}</td><td>{_usd(net)}</td><td>${dd:,}</td>{rep}</tr>'
    if slug is None:
        t, w, pf, net, dd, rn, rdd = PICKS_TOTAL
        rep = f"<td>{_usd(rn)}<small>max DD ${rdd:,}</small></td><td></td><td></td>" if SHOW_REPLAY else ""
        body += f"<tr class=\"tot\"><td>All together</td><td></td><td>{t:,}</td><td>{w:.1f}%</td><td>{pf:.2f}</td><td>{_usd(net)}</td><td>${dd:,}</td>{rep}</tr>"
    cap = "In-sample + forward" + (" vs the same settings on 2021&ndash;25" if SHOW_REPLAY else "") + " · 1 micro · after fees and slippage"
    return f'<div class="tbl-wrap"><table class="picks"><caption>{cap}</caption>{head}<tbody>{body}</tbody></table></div><p class="note">{PICKS_NOTE}</p>'


def _curve(name):
    """Cumulative daily net for one strategy over the whole record, from the tracker data."""
    plain = name.replace("&amp;", "&")
    s = next((x for x in tracker.STRATS if x["name"] == plain), None)
    if not s:
        return [0, 0]
    eq = [0.0]
    for d in s["days"]:
        eq.append(eq[-1] + d[1])
    return eq


def _spark(eq, w, h, cls, area=False):
    hi, lo = max(eq), min(0, min(eq))
    n = max(len(eq) - 1, 1)
    pts = [(i / n * w, 2 + (hi - v) / ((hi - lo) or 1) * (h - 4)) for i, v in enumerate(eq)]
    d = "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    fill = f'<path class="pk-area" d="{d}L{w},{h}L0,{h}Z"/>' if area else ""
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true">{fill}<path class="pk-ln" d="{d}"/>'
            f'<circle class="pk-tip" cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="2.5"/></svg>')


# Strategy table: sort pills, a Ranked / By market view, and the family filter from the cards above.
# Rows are re-laid each time; in market view a header goes in front of each market that still has a visible row.
PK_JS = """<script>(()=>{const w=document.querySelector('.pk-wrap');if(!w)return;const r=w.querySelector('.pk-rows');
const rows=[...r.querySelectorAll('.pk')],hd=[...r.querySelectorAll('.pk-grp')],cap=w.querySelector('.pk-cap'),cap0=cap.textContent,clr=w.querySelector('.pk-clear'),tot=w.querySelector('.pk-tot'),fm=document.querySelectorAll('.fm-row'),h2=document.querySelector('.pk-h2');
let key='net',view='rank',fam='';
const lay=()=>{const v=e=>+e.dataset[key],asc=key==='dd';
rows.forEach(e=>e.hidden=!!fam&&e.dataset.fam!==fam);
const s=rows.filter(e=>!e.hidden).sort((a,c)=>asc?v(a)-v(c):v(c)-v(a));
let out=s;if(view==='mkt'){out=[];hd.forEach(h=>{const g=s.filter(e=>e.dataset.mk===h.dataset.mk);h.hidden=!g.length;out.push(h,...g)})}else hd.forEach(h=>h.hidden=true);
[...out,...rows.filter(e=>e.hidden)].forEach(e=>r.appendChild(e));rows.forEach(e=>e.classList.toggle('top',view!=='mkt'&&e===s[0]));
w.classList.toggle('by-mkt',view==='mkt');
if(h2)h2.innerHTML=view==='mkt'?'Results <span class="gold">by market.</span>':'Results <span class="gold">by strategy.</span>'};
const pills=(sel,set)=>w.querySelectorAll(sel+' button').forEach(b=>b.onclick=()=>{w.querySelectorAll(sel+' button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)});set(b.dataset.k);lay()});
pills('.pk-sort',k=>key=k);pills('.pk-view',k=>view=k);
const show=f=>{fam=f;tot.hidden=!!f;clr.hidden=!f;
fm.forEach(b=>{const on=b.dataset.fam===f;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
cap.textContent=f?'Showing '+[...fm].find(b=>b.dataset.fam===f).dataset.label+' only':cap0;lay()};
fm.forEach(b=>{const go=e=>{if(e.target.closest('a'))return;show(fam===b.dataset.fam?'':b.dataset.fam)};b.onclick=go;b.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();go(e)}}});
clr.onclick=()=>show('');lay()})();</script>"""

# Market order and names follow the tracker's market chips (assets/tracker.js NAMES).
MKT_ORDER = [("MNQ", "Nasdaq 100"), ("MES", "S&amp;P 500"), ("MYM", "Dow Jones"), ("M2K", "Russell 2000"), ("MGC", "Gold"),
             ("SIL", "Silver"), ("PL", "Platinum"), ("MHG", "Copper"), ("MCL", "Crude Oil"), ("M6E", "Euro")]


def picks_list():
    """Strategy table: one row per strategy (no rank numbers), sortable, with a By market view; rows expand into details."""
    top_net = max(p[7] for p in PICKS)
    rows = []
    for n, mk, ch, sl, t, w, pf, net, dd, *_ in sorted(PICKS, key=lambda p: -p[7]):
        eq = _curve(n)
        sh, so = _ratios([_BY_NAME[n.replace("&amp;", "&")]])
        tk = n.split()[0]
        ratio = round(net / dd, 1) if dd else 0
        rows.append(f'''<details class="pk" data-fam="{sl}" data-mk="{tk}" data-net="{net}" data-dd="{dd}" data-ratio="{ratio}" data-wr="{w}" data-pf="{pf}" data-sh="{sh}">
  <summary>
    <span class="pk-name"><b>{n}</b><small><span class="pk-mk">{MKT_SHORT.get(mk, mk)} &middot; </span>{ch} chart<span class="pk-mwr">{w:.1f}% win <i>&middot; DD ${dd:,}</i></span></small></span>
    {_spark(eq, 110, 32, "pk-sp")}
    <span class="pk-wr"><i style="--w:{w}%"></i><em>{w:.1f}%</em></span>
    <span class="pk-r pk-dd">&minus;${dd:,}</span>
    <span class="pk-r">{ratio:.1f}x</span>
    <span class="pk-pf">{pf:.2f}</span>
    <span class="pk-r pk-sh">{sh:.2f}</span>
    <span class="pk-net" style="--n:{net / top_net:.2f}">{_usd(net)}</span>
    <span class="pk-chev" aria-hidden="true"></span>
  </summary>
  <div class="pk-body">
    <div class="pk-chart">{_spark(eq, 600, 120, "pk-big", area=True)}<span>Equity, in-sample + forward &middot; after costs</span></div>
    <dl class="pk-k">
      <div><dt>Net after costs</dt><dd class="g">{_usd(net)}</dd></div>
      <div><dt>Win rate</dt><dd>{w:.1f}%</dd></div>
      <div><dt>Profit factor</dt><dd>{pf:.2f}</dd></div>
      <div><dt>Sharpe</dt><dd>{sh:.2f}</dd></div>
      <div><dt>Sortino</dt><dd>{so:.2f}</dd></div>
      <div><dt>Max drawdown</dt><dd>${dd:,}</dd></div>
      <div><dt>Trades</dt><dd>{t:,}</dd></div>
      <div><dt>Chart</dt><dd>{ch}</dd></div>
      <div><dt>First trade</dt><dd>{tracker._d(_BY_NAME[n.replace("&amp;", "&")]["days"][0][0])}</dd></div>
    </dl>
  </div>
</details>''')
    grp = "".join(f'<div class="pk-grp" data-mk="{tk}" hidden><b>{nm}</b><small>{tk}</small></div>' for tk, nm in MKT_ORDER)
    t, w, pf, net, dd, *_ = PICKS_TOTAL
    on = lambda k, d: (' class="on" aria-pressed="true"' if k == d else ' aria-pressed="false"')
    sort = "".join(f'<button type="button"{on(k, "net")} data-k="{k}">{lab}</button>'
                   for k, lab in [("net", "Net"), ("dd", "Max drawdown"), ("ratio", "Net / DD"), ("wr", "Win rate"), ("pf", "PF"), ("sh", "Sharpe")])
    view = "".join(f'<button type="button"{on(k, "rank")} data-k="{k}">{lab}</button>' for k, lab in [("rank", "Ranked"), ("mkt", "By market")])
    return f'''<div class="lab-h lab-h2"><span class="eyebrow">Detail</span><h2 class="pk-h2">Results <span class="gold">by strategy.</span></h2><p>Every strategy on its own, same record, same costs. Switch to By market to see which markets carry more than one approach. Tap a row for its equity curve and full numbers.</p></div>
<div class="pk-wrap">
  <div class="pk-top"><span class="pk-cap" aria-live="polite">In-sample + forward &middot; 1 micro &middot; after fees and slippage</span><button type="button" class="pk-clear" hidden>Show all</button>
    <div class="pk-ctl"><div class="pk-view" role="group" aria-label="View">{view}</div><div class="pk-sort" role="group" aria-label="Sort by"><span>Sort</span>{sort}</div></div></div>
  <div class="pk-head" aria-hidden="true"><span>Strategy</span><span>Equity</span><span>Win rate</span><span>Max DD</span><span>Net / DD</span><span>PF</span><span title="Annualised, daily net">Sharpe</span><span>Net</span><span></span></div>
  <div class="pk-rows">{grp}{"".join(rows)}</div>
  <div class="pk-tot"><span class="pk-name"><b>All together</b><small>{t:,} trades &middot; one contract each<span class="pk-mwr">{w:.1f}% win <i>&middot; DD ${dd:,}</i></span></small></span><span></span><span class="pk-wr"><i style="--w:{w}%"></i><em>{w:.1f}%</em></span><span class="pk-r pk-dd">&minus;${dd:,}</span><span class="pk-r">{net / dd:.1f}x</span><span class="pk-pf">{pf:.2f}</span><span class="pk-r pk-sh">&ndash;</span><span class="pk-net">{_usd(net)}</span><span></span></div>
</div>
<p class="note">{PICKS_NOTE} {RATIO_NOTE} The tracker below shows the same record day by day.</p>
{PK_JS}'''


def badge(status):
    label, cls = STATUS[status]
    return f'<span class="status {cls}">{label}</span>'


# ---------------------------------------------------------------------------------------------------------------
# Backtested strategies: one entry per tested family
# Each: slug, name, status, group, markets, scope, idea, tested (list), results (html), verdict, lesson
# ---------------------------------------------------------------------------------------------------------------
FAMILIES = [
    dict(
        slug="orb-imbalance", name="Opening range: Imbalance", status="no-edge", group="Opening range and session",
        markets="MGC, MES, MYM, MNQ, SIL, PL", scope="5m and 15m charts · tuned on Oct 2025 to Oct 2026 · replayed on Oct 2021 to Oct 2025",
        idea="Mark the high and low of a fixed 30-minute window. Trade the first close beyond that range, or the first fair-value gap that forms after it, with the stop on the other side of the range.",
        tested=[
            "Hundreds of thousands of setting combinations per market (window start, entry type, stop, target, filters), searched on the most recent 12 months.",
            "The best setting per market was replayed unchanged on four earlier years it had never seen.",
            "One market (MYM) also got a pre-registered out-of-sample test, written down before it was run.",
            "15 trader-designed filters (trend, volatility, session, day-of-week and more) were added to the best gold version, each compared against a random placebo filter.",
        ],
        results="""<table><thead><tr><th>Pick</th><th>12 months, in-sample (picked here)</th><th>2021 to 2025, unseen</th></tr></thead><tbody>
<tr><td>MGC #1</td><td>323 trades · 71% WR · +$7,403</td><td>1,362 trades · 52% WR · &minus;$4,666 · DD $4,900</td></tr>
<tr><td>MYM #1 (pre-registered)</td><td>122 trades · 80% WR · +$1,844</td><td>549 trades · 53% WR · &minus;$2,074</td></tr>
<tr><td>MES #1</td><td>76 trades · 71% WR · +$821</td><td>264 trades · 58% WR · +$77</td></tr>
<tr><td>MGC #2 (pre-registered)</td><td>90 trades · 84% WR · +$2,412</td><td>294 trades · 66% WR · &minus;$323</td></tr>
</tbody></table>
<p>The in-sample column is the best result out of a very large search on the same data, so it is expected to look good. The added trader filters: 0 of 15 beat a random placebo filter, and all 15 made the base version worse.</p>""",
        verdict="Exploratory, requires forward testing. The results sit within what a random search produces. The picked settings sit inside what a random-direction search produces, and both pre-registered out-of-sample tests failed.",
        lesson="A 70 to 80% win rate on the year you optimised on is the normal output of a big search, not a sign of an edge. Random-direction picks from the same pipeline also showed 77 to 92% win rates.",
    ),
    dict(
        slug="orb-break-and-hold", name="Opening range: Break and Hold", status="no-edge", group="Opening range and session",
        markets="MGC, MES, MYM, MNQ", scope="15m signals · two windows per day · same tune-then-replay design",
        idea="Five levels inside each opening range (high, 75%, middle, 25%, low). A 15-minute candle that closes beyond a level is a 'hold', and the trade goes in that direction with an EMA trend filter.",
        tested=[
            "Full grid of windows, levels, filters and exits on four markets, ranked on the last 12 months.",
            "Walk-forward check: choose the best setting on the first half of the year, then trade it on the second half.",
            "The best MYM setting was replayed unchanged on 2021 to 2025.",
        ],
        results="""<table><thead><tr><th>Check</th><th>Result</th></tr></thead><tbody>
<tr><td>MGC walk-forward</td><td>first half, picked there: +$10,889 · second half, unseen: &minus;$955</td></tr>
<tr><td>MYM #1, in-sample 12m</td><td>245 trades · 71% WR · +$2,660</td></tr>
<tr><td>MYM #1, 2021 to 2025 unseen</td><td>1,064 trades · 64% WR · &minus;$1,812 · DD $2,844</td></tr>
</tbody></table>""",
        verdict="Exploratory, requires forward testing. The results sit within what a random search produces on any of the four markets.",
        lesson="A walk-forward collapse (large profit on the half you chose from, a loss on the next half) is the fastest way to spot an over-fitted setting.",
    ),
    dict(
        slug="orb-overnight-bias", name="Opening range: Overnight Bias", status="exploratory", group="Opening range and session",
        markets="MNQ, MES", scope="15m charts · 1 contract · default settings · replayed on 2021 to 2025 · one trade a day at most",
        idea="The overnight session picks the side. Mark the high and low from 23:00 to 08:30 Chicago time. If the 08:30 open sits in the top third of that range, only longs are allowed that day; in the bottom third, only shorts; in the middle third, no trade. Then wait for the first 15-minute candle after the first one to close beyond the opening candle's high or low in that direction, with ADX(14) above 20. The stop is 0.3 times the average daily range of the last 15 sessions, the target three times the stop, and every trade is closed by 14:30 Chicago time and by 22:00 GMT+3.",
        tested=[
            "The rules come from a public video and run on their default settings. About 25 other stop sizes were tried; the default stayed because none did better on both markets.",
            "Replayed unchanged on October 2021 to October 2025: Nasdaq made +$13,173 over 396 trades with every year positive; the S&amp;P 500 made +$3,183.",
            "Rebuilt in TradingView with $0.61 commission per side and one tick of slippage on every market and stop fill.",
            "The TradingView trades matched the research replay day for day, side for side and entry time for entry time on both markets.",
            "Every trade opens and closes between 01:00 and 22:00 GMT+3. Most of them end at the time exit, not at the target.",
        ],
        results="",
        verdict="Exploratory, requires forward testing. The win rate is close to a coin flip, and the result rests on the average win being larger than the average loss.",
        lesson="Nasdaq and the S&amp;P 500 traded on most of the same days, so the second market is not a second, independent result. Read them as one idea seen twice.",
    ),
    dict(
        slug="orb-two-window", name="Opening range: Two-Window", status="no-edge", group="Opening range and session",
        markets="MGC, MNQ, SIL, PL, M2K, MCL, MHG, M6E, MYM", scope="1m charts · tuned on the last 12 months · replayed on 2021 to 2025",
        idea="Two independent opening-range windows per day. Entry on a candle close beyond enabled range levels, with an optional 'reclaim' entry and an opening-range size filter.",
        tested=[
            "Grid search on nine markets; best setting per market locked.",
            "Each pick compared against ten random-direction searches run through the identical pipeline.",
            "Out-of-sample replay of every pick on 2021 to 2025.",
        ],
        results="""<table><thead><tr><th>Pick</th><th>12 months, in-sample</th><th>2021 to 2025, unseen</th></tr></thead><tbody>
<tr><td>SIL #1</td><td>145 trades · 90% WR · +$21,156</td><td>541 trades · 75% WR · &minus;$2,657</td></tr>
<tr><td>MGC #1</td><td>152 trades · 80% WR · +$9,517</td><td>644 trades · 66% WR · &minus;$374</td></tr>
<tr><td>PL #1</td><td>79 trades · 89% WR · +$13,839</td><td>409 trades · 68% WR · &minus;$967</td></tr>
<tr><td>MCL #1</td><td>151 trades · 83% WR · +$2,645</td><td>601 trades · 66% WR · &minus;$2,193</td></tr>
</tbody></table>
<p>PL was the only pick that beat all ten random-direction searches and passed its walk-forward check. It still lost on the four unseen years, so it stays exploratory, not promising.</p>""",
        verdict="Exploratory, requires forward testing. Every pick lost money on the unseen years.",
        lesson="Even a pick that beats its random-direction null can fail on unseen data when the sample is thin (85 trades). Passing one check is not validation.",
    ),
    dict(
        slug="initial-balance", name="Initial Balance (multi-session)", status="no-edge", group="Opening range and session",
        markets="MGC, MNQ, MHG, M6E, SIL, MYM, MCL, M2K, MES", scope="1m charts · Tokyo, London and New York slots · tuned 12m, replayed 2021 to 2025",
        idea="The first hour of a session sets the Initial Balance. Trade rejections of its edges, immediate breakouts, or breakouts followed by a retest, with targets at the midpoint and 0.5x to 2x extensions.",
        tested=[
            "Up to three independent one-hour engines per day, three entry models and a range of extensions, searched per market.",
            "Out-of-sample replay of the best settings on 2021 to 2025.",
            "A separate study of breakout continuation and fades in Tokyo and London.",
        ],
        results="""<table><thead><tr><th>Pick</th><th>12 months, in-sample</th><th>2021 to 2025, unseen</th></tr></thead><tbody>
<tr><td>MGC #1</td><td>231 trades · 80% WR · +$5,006</td><td>1,126 trades · 76% WR · &minus;$2,733 · DD $3,947</td></tr>
<tr><td>MNQ #1</td><td>417 trades · 81% WR · +$8,383</td><td>1,664 trades · 73% WR · &minus;$2,803</td></tr>
<tr><td>MHG #1</td><td>375 trades · 51% WR · +$7,156</td><td>1,320 trades · 41% WR · &minus;$7,693</td></tr>
</tbody></table>
<p>Notice the MGC row: a 76% win rate on unseen data, and still a loss. Small targets win often, and the few full-size losses take it all back.</p>""",
        verdict="Exploratory, requires forward testing. The results sit within what a random search produces. Two narrow Tokyo/London variants remain exploratory, with too few trades and edges too small to matter after costs.",
        lesson="A high win rate is not an edge. What matters is average net profit per trade compared with the round-trip cost.",
    ),
    dict(
        slug="nightly-drift", name="Nightly rule: evening reopen to next session", status="exploratory", group="Opening range and session",
        markets="MYM, MES, MNQ, M2K", scope="1m charts · one trade a night · rules written down before the 2021 to 2025 test",
        idea="Note the price at 15:00 New York. Buy one contract at the 18:15 evening reopen, every eligible night. The target is the 15:00 price when it sits at least 9 points above the entry, otherwise a quarter of the 20-day cash-session ATR; the stop is one full ATR below; anything still open is closed at 14:55 the next afternoon.",
        tested=[
            "One fixed rule set, written down before the four-year test window was opened, with no grid search.",
            "The same rule on four index micros: Dow, S&amp;P 500, Nasdaq 100 and Russell 2000.",
            "A holiday and half-day calendar, set before any profit was computed.",
            "The script was checked trade by trade against an independent replica of the rules.",
            "Every-night entries compared with entries only after a weak close.",
        ],
        results="",
        verdict="Exploratory, requires forward testing.",
        lesson="A close target and a far stop produce a high win rate by construction. Here a 77% win rate came with an average win of about $47 and an average loss of about $134, so the edge per trade is small. Always set the win rate against the size of the average loss and against simply buying every day.",
    ),
    dict(
        slug="index-book", name="Index Book B3: three session rules on index micros", status="exploratory", group="Opening range and session",
        markets="MNQ, MYM", scope="1m charts · long only · 1 contract per rule · rules written down before the 2021 to 2025 test",
        idea="Three fixed rules run together as one book. VWAP rebound: after a session that closed in its bottom quarter, buy the first 5-minute block between 10:00 and 10:55 New York that closes higher while still under VWAP, and exit at VWAP or 12:00. Gap-down rebound: when the prior day's RSI(5) is above 70 and the market opens 0.2 ATR or more under the prior close, buy the open and exit at 10:30. Afternoon momentum, Nasdaq only: when MNQ is up more than half an ATR from the open by 13:00 and the prior close is above the one before and above the 200-day average, buy and exit at 22:00 GMT+3. No stops.",
        tested=[
            "Each rule was written down and hashed before the 2021 to 2025 years were opened, with no parameter grid.",
            "The three rules on each of four index micros; the book keeps seven market and rule pairs.",
            "Fifteen later changes to add trades, raise the win rate or cut risk, each checked against held-back 2023 to 2025 data. None was kept.",
            "Every trade opens and closes between 16:30 and 22:00 GMT+3.",
            "The TradingView script was checked against the research replay: same trade count on MNQ.",
        ],
        results="",
        verdict="Exploratory, requires forward testing. A forward paper test started on 22 October 2026.",
        lesson="A book of small rules can look smooth while one market does the work. Last year Nasdaq made most of the money. Check each market on its own before trusting the total.",
    ),
    dict(
        slug="metals-stretch", name="Metals stretch fades: silver and gold", status="exploratory", group="Price action and levels",
        markets="SIL, MGC", scope="15m charts · 1 contract · settings picked on Oct 2025 to Dec 2026 · not tested on 2021 to 2025",
        idea="Rules that bet a stretched move snaps back a little. Silver, 15m: after five closes in a row that move at least two ATRs, while volatility is above its 200-bar median, trade the other way between 01:00 and 15:00 GMT+3. Gold, 15m: short when RSI(3) is above 80 and price is above the 200 EMA, once a day between 15:00 and 21:30 GMT+3. Each takes a small target (0.4 to 0.5 ATR) against a wide stop (2 to 3 ATR) and is flat by 22:00 GMT+3.",
        tested=[
            "The settings were picked from a search of about 5.5 million combinations on the 12 months to 21 October 2026 and the six weeks after it.",
            "Each rule was rebuilt in TradingView with commission, one tick of slippage and a one-tick trade-through on targets, and run with the bar magnifier on.",
            "TradingView trade counts were checked against the research engine: within a few trades for gold, two fewer for silver with five more stops.",
            "Every trade opens and closes between 01:00 and 22:00 GMT+3.",
        ],
        results="",
        verdict="Exploratory, requires forward testing. These rules have not been tested on 2021 to 2025.",
        lesson="A target a fraction of the stop gives a win rate above 90% by construction, and the year still depends on a few weeks. Silver made three quarters of its year from January to March while the metal ran. Read the size of the average loss and the months the profit came from before the win rate.",
    ),
    dict(
        slug="study-candidates", name="Candidates from the 325-variant study", status="exploratory", group="Portfolio", paper=True,
        markets="MNQ, MES, MYM, M2K, PL", scope="Two-year development window, then unseen weeks from 22 Oct 2026 · rules and settings unchanged",
        idea="Strategies the study <a href=\"/research/profitable-backtests/\">Do Profitable Backtests Survive?</a> named as candidates for prospective validation and that were not on this page yet. Each one made money over the two-year window and on the three years before it. The study explains how they were chosen; exact rules and settings are not published.",
        tested=["325 variants of 67 strategies across ten markets, one contract, after fees and slippage.",
                "Checked on the three years before the development window: 108 of the 147 profitable backtests lost money there.",
                "Shortlisted variants faced cost, random-entry, neighbouring-settings, Monte Carlo and correlation tests."],
        results="",
        verdict="Candidates for prospective validation. Exploratory, requires forward testing.",
        lesson="A backtest that also made money on years it never saw is a better starting point, not a finished strategy. Three of these lost money in the first unseen weeks, and the page shows them as they are.",
    ),
    dict(
        slug="asian-range-breakout", name="Asian range breakout (gold)", status="exploratory", group="Opening range and session",
        markets="MGC", scope="1h chart · rules written before testing · split 2025 / 2026",
        idea="Mark the range of the Asian session. Trade the breakout during London and New York hours, stop at the other side of the range, target 1R, time exit in the afternoon.",
        tested=[
            "One rule set written down before any test (no grid search).",
            "In-sample year 2025, then an out-of-sample test on 2026 to October.",
        ],
        results="""<table><thead><tr><th>Window</th><th>Trades</th><th>Win rate</th><th>Profit factor</th><th>Avg per trade</th><th>Max DD</th></tr></thead><tbody>
<tr><td>Full period</td><td>389</td><td>56%</td><td>1.38</td><td>+$45.6</td><td>$5,670</td></tr>
<tr><td>2026 out-of-sample</td><td>168</td><td>58%</td><td>1.44</td><td>+$70.2</td><td>$3,246</td></tr>
</tbody></table>""",
        verdict="Exploratory (on hold). It passed its own out-of-sample bar, but a reviewer asked for gold data back to 2015 before anything can be concluded, and that test has not been run. The drawdown is also above the $2,000 limit for one contract.",
        lesson="One good out-of-sample year is a reason to test further, not a reason to trade. A reviewer asked for about ten years of gold history before going further.",
    ),
    dict(
        slug="smt-divergence", name="SMT divergence", status="no-edge", group="Price action and levels",
        markets="MNQ, MES, MYM, MGC, SIL, PL (8 market pairs)", scope="1m to 15m · reversal and filter versions",
        idea="When one of two related markets makes a new high or low and the other does not, the move is expected to fail and reverse.",
        tested=[
            "General SMT reversal across eight market pairs.",
            "SMT as a filter inside other setups (Initial Balance fades, GIFVG).",
            "A narrow New York pre-session version on MNQ.",
        ],
        results="""<ul>
<li>General reversal: no directional edge. Results matched a random-direction control.</li>
<li>London Initial Balance fade on MES when MNQ has not broken: 147 trades, about +$5 per contract (+0.08R). The mirror trade was negative. Exploratory.</li>
<li>New York pre-session MNQ version: 21 trades in-sample and 8 out-of-sample. Far too few to judge.</li>
</ul>""",
        verdict="Exploratory as a general reversal signal, requires forward testing. Two narrow versions are logged as exploratory because the samples are tiny.",
        lesson="Divergence feels predictive on a chart because you remember the reversals. Counted over every occurrence, it was no better than a coin flip on direction.",
    ),
    dict(
        slug="ifvg-breaker", name="iFVG and breaker blocks", status="no-edge", group="Price action and levels",
        markets="10 markets: MNQ, MES, MYM, M2K, MGC, SIL, PL, MCL, MHG, M6E", scope="5m and 15m · 360 settings · out-of-sample test 2021 to 2025",
        idea="After a liquidity sweep and a market-structure shift, an inverted fair-value gap that overlaps a breaker block marks a zone. Enter with a limit order in the zone, stop beyond the sweep.",
        tested=[
            "360 settings per market, plus versions with only the iFVG or only the breaker.",
            "Random-direction null and walk-forward on the last 12 months.",
            "Pre-registered out-of-sample test on 2021 to 2025 for one primary setting per market.",
        ],
        results="""<ul>
<li>The best 12-month setting sat inside the random-direction null on 9 of 10 markets.</li>
<li>Walk-forward second half was zero or negative on 9 of 10.</li>
<li>Out-of-sample test: 0 of 10 primaries passed. Average result per trade ranged from &minus;0.23R to +0.03R after costs.</li>
</ul>""",
        verdict="Exploratory, requires forward testing, in this scope.",
        lesson="A confluence of two concepts needs a placebo test (fake zones of the same size), not just a test of each part on its own.",
    ),
    dict(
        slug="gifvg", name="GIFVG checklist", status="no-edge", group="Price action and levels",
        markets="MNQ, MES, MYM, MGC, SIL, PL", scope="5m higher-timeframe gap + 1m inversion · 2021 to 2026",
        idea="A higher-timeframe fair-value gap, confirmed by a 1-minute inversion after a liquidity raid with SMT, targeting the range extreme.",
        tested=["The full checklist, plus six ablations that remove one condition at a time.", "2,538 trades pooled across six markets."],
        results="""<ul>
<li>All 42 market and version cells were negative per trade after costs.</li>
<li>Pooled: &minus;0.21R per trade (upper 95% bound &minus;0.15R).</li>
<li>The same entries with a random direction also lost about &minus;0.22R, so cost and payoff shape decided the result, not the pattern.</li>
</ul>""",
        verdict="Exploratory, requires forward testing, in this scope.",
        lesson="If random entries with the same stops and targets lose about the same amount, the pattern is adding nothing.",
    ),
    dict(
        slug="key-level-retests", name="Key-level break and retest", status="no-edge", group="Price action and levels",
        markets="MNQ, MES, MYM", scope="5m and 15m · 23 level types · 540 settings",
        idea="Break of a key level (prior day high/low, session highs/lows, opens and more), then a retest that holds, or a failed break with a wick reclaim.",
        tested=["23 level types, two entry models, three exit styles, plus VIX and cross-market filters.", "Gross check before costs, on both the real and the flipped direction."],
        results="""<ul>
<li>Before costs, the average result was negative on the real side in 36 of 36 groups, and on the flipped side in 35 of 36.</li>
<li>No setting survived the random-direction null or walk-forward.</li>
</ul>""",
        verdict="Exploratory, requires forward testing. Formally closed as insufficient evidence on statistical power, with the family closed in this scope.",
        lesson="Check the gross result on both directions before any optimisation. If both lose before costs, no filter or exit will rescue it.",
    ),
    dict(
        slug="support-resistance-pivots", name="Support and resistance with pivots", status="no-edge", group="Price action and levels",
        markets="10 markets", scope="5m and 15m · 1,440 settings · out-of-sample test 2021 to 2025",
        idea="Swing-based support and resistance zones that line up with daily floor pivots or Camarilla levels. Trade the bounce, the break, or the break and retest.",
        tested=["1,440 settings across ten markets.", "Pre-registered out-of-sample test on 2021 to 2025, Holm-corrected across 20 primaries."],
        results="""<ul>
<li>Out-of-sample pooled primary (15m bounce at confluence): &minus;0.095R per trade, 95% interval &minus;0.115R to &minus;0.074R, with full statistical power.</li>
<li>0 of 20 primaries passed after Holm correction.</li>
</ul>""",
        verdict="Exploratory, requires forward testing. Family closed in this scope.",
        lesson="A precise negative result is still a result: this test had enough trades to rule out an edge of the size that would matter.",
    ),
    dict(
        slug="psar-ema200", name="Parabolic SAR with 200 EMA", status="no-edge", group="Trend and momentum",
        markets="MGC, SIL, PL, MHG, M2K", scope="5m to 60m · volume and delta filters · out-of-sample test on MGC 30m",
        idea="Take Parabolic SAR flips only in the direction of the 200 EMA, with volume above average.",
        tested=["Timeframe scan from 5 to 60 minutes and filter tuning on the last 12 months.", "Out-of-sample replay of the gold 30m version on 2021 to 2025."],
        results="""<ul>
<li>Best 12-month picks sat inside the random-direction null (MGC 0.885, SIL 0.495 percentile; 0.95 needed).</li>
<li>Walk-forward second half was negative or broke the $2,000 drawdown limit in 9 of 15 cases.</li>
<li>MGC 30m out-of-sample replay: profit factor 0.75, &minus;$8,012.</li>
</ul>""",
        verdict="Exploratory, requires forward testing.",
        lesson="Classic indicator combinations are already in every chart package. Expect them to be priced in, and test them like anything else.",
    ),
    dict(
        slug="ema-vwap-momentum", name="EMA and VWAP momentum", status="no-edge", group="Trend and momentum",
        markets="MES, MNQ, MYM, MGC", scope="5m · 720 settings · 2021 to 2026 · out-of-sample test",
        idea="Enter when a fast EMA crosses the session VWAP (or a slower EMA), with a volume filter and a daily trend bias.",
        tested=["EMA12 x VWAP crosses on MES and MYM.", "720 momentum settings with volume and daily bias, with an out-of-sample test on 2021 to 2025."],
        results="""<ul>
<li>Gross edge was about $0.10 to $1 per trade against a $2 to $4 round-trip cost.</li>
<li>Out-of-sample test: 0 of 12 passed. The best one made +$224 over four years (t = &minus;0.22, so indistinguishable from zero).</li>
<li>12-month to 6-month walk-forward was negative on all four markets.</li>
</ul>""",
        verdict="Exploratory, requires forward testing.",
        lesson="Compare the average gross profit per trade with the round-trip cost first. If the edge is smaller than the cost, nothing else matters.",
    ),
    dict(
        slug="monday-high-low", name="Monday high and low", status="no-edge", group="Price action and levels",
        markets="MNQ, MES, MYM", scope="9,120 settings · 12m search · out-of-sample test 2021 to 2025",
        idea="Monday's high and low act as weekly reference levels. Trade the reaction at the next session open, or a sweep and reclaim during the week.",
        tested=["9,120 settings on the last 12 months.", "Pre-registered out-of-sample test of the best four on 2021 to 2025."],
        results="""<ul>
<li>12-month picks beat the selection null only weakly, and walk-forward failed on all three markets.</li>
<li>Out-of-sample: 4 of 4 not validated. MNQ primary &minus;0.056R per trade.</li>
</ul>""",
        verdict="Exploratory, requires forward testing, in this scope.",
        lesson="A weak pass on correlated markets (three US indices) counts as one result, not three.",
    ),
    dict(
        slug="iv-walls", name="Options open-interest walls", status="no-edge", group="Price action and levels",
        markets="MES, MNQ", scope="Quarterly and serial ES/NQ options · 5m and 15m · 72 settings per model",
        idea="The strikes with the largest open interest above and below price act as walls: price rejects them or breaks through and retests.",
        tested=["Three models (wick rejection, breakout, break and retest).", "Every setting run on the real walls and on placebo strikes the same distance away.", "Open interest used only as it was known at the time (2 to 5 days old)."],
        results="""<ul>
<li>All six market and model cells lost after costs: &minus;0.03R to &minus;0.27R per trade.</li>
<li>The best wall settings were no better than the best placebo settings.</li>
</ul>""",
        verdict="Exploratory, requires forward testing, in this scope. Weekly and 0DTE options were not tested.",
        lesson="Placebo levels are the fair test for any level-based idea. If made-up levels do as well, the real ones carry no information.",
    ),
    dict(
        slug="daily-trend", name="Daily trend signals traded intraday", status="no-edge", group="Trend and momentum",
        markets="10 markets", scope="EWMAC and TSMOM signals · entries at 01:00, 10:00 or 16:30 GMT+3 · out-of-sample test 2022 to 2025",
        idea="Use a classic daily trend signal (moving-average crossover or 12-month momentum) to choose the direction, then hold only inside the trading day.",
        tested=["Four literature-fixed variants, about 8,850 trades each.", "Pre-registered out-of-sample test with Holm correction and power calculated in advance."],
        results="""<ul>
<li>All four were negative after costs: &minus;0.031R to &minus;0.043R per trade.</li>
<li>Gross results before costs were also slightly negative.</li>
<li>Power was 0.77 to 1.00, so an edge of a useful size would likely have been detected.</li>
</ul>""",
        verdict="Exploratory, requires forward testing.",
        lesson="Trend following earns over weeks and months. Cutting it into single sessions removes most of what it captures.",
    ),
    dict(
        slug="intraday-momentum", name="Market intraday momentum", status="no-edge", group="Trend and momentum",
        markets="MES, MNQ, MYM, M2K", scope="Gao et al. (2018) and Baltussen et al. (2021) rules · out-of-sample test 2021 to 2025",
        idea="Published research found that the first half hour of the day predicts the direction of the last half hour.",
        tested=["Five pre-registered versions, including the papers' own last-half-hour trade.", "No parameters were fitted."],
        results="""<ul>
<li>All five lost after costs: &minus;$2.17 to &minus;$28.61 per day.</li>
<li>The predictive link faded year by year: +0.15 in 2021, +0.07, +0.01, then negative from 2024.</li>
<li>Inside the allowed trading hours the gross gain was about $1 to $2 per trade, below a $2.20 to $3.70 round trip.</li>
</ul>""",
        verdict="Exploratory, requires forward testing. Exhausted in scope.",
        lesson="Published effects decay once they are known. Check the effect year by year before trusting a paper's full-period average.",
    ),
    dict(
        slug="noise-area", name="Noise-area momentum", status="observe", group="Trend and momentum",
        markets="MNQ (lead), MES, MYM, M2K, MGC and 7 more", scope="Zarattini, Aziz and Barbon (2024) rule · out-of-sample tests 2021 to 2026",
        idea="Build a band around the open from the average move at each minute over the last 14 days. Trade only when price leaves the band and is on the same side of VWAP; otherwise stay flat.",
        tested=["The published rule, unchanged, on MNQ (with MES as a control).", "The same rule on the other index micros, on Tokyo and London sessions, and on seven more markets."],
        results="""<ul>
<li>MNQ, New York hours: now in forward testing. Details on the <a href="/research/under-observation/">In forward testing</a> page.</li>
<li>MES control: &minus;$4.16 per trade. MYM: &minus;$1.71. M2K: &minus;$5.27.</li>
<li>Tokyo and London anchors: not validated on MNQ or MGC.</li>
<li>Seven other markets (MYM, M2K, SIL, PL, MCL, MHG, M6E): 0 of 7 profitable, &minus;$18,326 combined.</li>
</ul>""",
        verdict="Under observation on MNQ only (formally insufficient evidence). Exploratory on every other market and session tested.",
        lesson="When an effect shows up on one market and nowhere else, treat that as a warning, not as confirmation.",
    ),
    dict(
        slug="box-breakouts", name="Consolidation box breakouts", status="no-edge", group="Price action and levels",
        markets="MNQ, MES, MGC", scope="1m and 5m · 12m search · 4-month untouched check",
        idea="Detect a tight consolidation box, then trade the breakout or the failed breakout back into the box.",
        tested=["Grid search on the last 12 months, random-direction null, walk-forward.", "One run of the unchanged picks on an untouched 4-month window."],
        results="""<table><thead><tr><th>Market</th><th>Null percentile (0.95 needed)</th><th>Untouched 4 months</th></tr></thead><tbody>
<tr><td>MNQ</td><td>0.27</td><td>161 trades · &minus;$180</td></tr>
<tr><td>MES</td><td>0.21</td><td>133 trades · &minus;$559</td></tr>
<tr><td>MGC</td><td>0.46</td><td>114 trades · &minus;$2,282</td></tr>
</tbody></table>""",
        verdict="Exploratory, requires forward testing. Formally insufficient evidence, because four months is too short to rule an edge out completely.",
        lesson="A pick that sits inside its random-direction null has nothing to explain. Further tuning cannot fix that.",
    ),
    dict(
        slug="volume-profile", name="Volume profile levels", status="no-edge", group="Price action and levels",
        markets="MNQ, MES, MGC", scope="POC, VAH, VAL, high and low volume nodes · 3,456 settings",
        idea="Trade rejections or acceptance at volume-profile levels built from sessions, consolidation boxes or the previous 4-hour candle.",
        tested=["3,456 settings, random-direction null with 1,000 seeds, walk-forward, untouched 4-month check.", "Shifted fake levels as a placebo."],
        results="""<ul>
<li>Before costs, the average result was about zero in all 40 level and trigger groups.</li>
<li>All three picks sat inside their null, walk-forward failed 3 of 3, and the untouched check lost on all three (&minus;$12, &minus;$535, &minus;$398).</li>
<li>Shifted fake levels did as well as the real ones.</li>
</ul>""",
        verdict="Exploratory, requires forward testing. Family closed in this scope.",
        lesson="If fake levels work as well as real ones, the levels are not the reason for the result.",
    ),
    dict(
        slug="amd-1h4h", name="1h and 4h AMD (accumulation, manipulation, distribution)", status="no-edge", group="Price action and levels",
        markets="MNQ, MES, MGC", scope="4 session anchors × 1h/4h × 2 triggers × 4 targets × 2 deadlines",
        idea="The first hour or four hours build a range (accumulation), a sweep of one side is the manipulation, and the reclaim starts the real move (distribution).",
        tested=["128 settings per market, ranked on the last 6 months of a 12-month window.", "200-seed random-direction null, walk-forward, untouched 4-month check."],
        results="""<ul>
<li>0 of 3 picks survived. Walk-forward failed on all three.</li>
<li>Untouched check, average per trade: MNQ &minus;0.56R, MES &minus;0.45R, MGC &minus;0.14R.</li>
</ul>""",
        verdict="Exploratory on MNQ and MGC. MES is formally insufficient evidence (only 21 trades in the check).",
        lesson="A popular narrative is not a mechanism. It has to be written as exact rules before it can be tested at all.",
    ),
    dict(
        slug="short-timeframe-trend", name="Short-timeframe trend following", status="exploratory", group="Trend and momentum",
        markets="MNQ, MES, MGC", scope="1m to 5m · EMA slope, N-bar breakout, strong bar · 504 settings",
        idea="Join short intraday trends early with a trailing or time-based exit.",
        tested=["504 settings with a gross check before costs.", "1,000-seed random-direction null, walk-forward, untouched 4-month check."],
        results="""<ul>
<li>1- and 2-minute signals had no gross edge on any market, so costs made them negative.</li>
<li>MNQ 5m 'strong bar' continuation looked best in exploration (+$8,061 over 381 trades, in-sample) but missed the full null (0.932), and its walk-forward pick lost.</li>
<li>Untouched check: +0.047R per trade with an interval from &minus;0.11R to +0.20R. All the profit came from 5 days.</li>
</ul>""",
        verdict="Exploratory. Formally insufficient evidence on MNQ and MES; no pick on MGC.",
        lesson="When five days make all the profit, the result describes those five days, not a repeatable rule.",
    ),
    dict(
        slug="microstructure-effects", name="Volume shocks and 1-minute reversals", status="unsuitable", group="Real but untradeable",
        markets="MGC, MNQ, MES", scope="1m bars · several studies",
        idea="Small, short-lived effects around abnormal volume and very short moves.",
        tested=["Reversal after abnormal-volume shocks.", "1-minute bounce after sharp bars.", "MNQ continuation after large moves away from the open.", "Passive limit orders around the last price."],
        results="""<ul>
<li>MGC after volume shocks: a real reversal of about 0.1 to 0.2 points, against a 0.78-point cost hurdle.</li>
<li>The 1-minute bounce turned out to be the bid-ask bounce, which you cannot capture with market orders.</li>
<li>MNQ continuation after large moves from the open: real before costs, but 83 to 87% of it came from the top 10 days.</li>
<li>Passive limits: filled mostly when price was about to go against them (adverse selection).</li>
</ul>""",
        verdict="Real effects, currently unsuitable. They exist in the data but are smaller than the cost of trading them, or too concentrated to rely on.",
        lesson="A statistically real effect and a tradeable edge are different things. The cost of the round trip decides.",
    ),
    dict(
        slug="cross-market-portfolio", name="Cross-market portfolio", status="no-edge", group="Portfolio",
        markets="MGC, MES, MYM, MNQ, SIL, PL, M2K, MCL, MHG, M6E", scope="The best opening range and Initial Balance picks, run together · 1 micro each",
        idea="Individually weak strategies on different markets, combined with risk managed at portfolio level, might add up to something steady.",
        tested=["The picks combined, settings never changed.", "Replay on 2021 to 2025, data none of them was chosen on.", "Also: a 'best 5' subset and a cross-market gap fade held for hours."],
        results="""<table><thead><tr><th></th><th>Last 12 months (where picks were chosen)</th><th>2021 to 2025 (unseen)</th></tr></thead><tbody>
<tr><td>Net, after costs</td><td>+$89,458</td><td>&minus;$31,794</td></tr>
<tr><td>Max drawdown</td><td>$1,549</td><td>$34,196</td></tr>
<tr><td>Win rate</td><td>75.5%</td><td>below 75% on most picks</td></tr>
<tr><td>Picks making money</td><td>All of them</td><td>One (+$77)</td></tr>
<tr><td>Years making money</td><td></td><td>0 of 5</td></tr>
</tbody></table>
<p>The left column is the best of many thousands of combinations on the same year, so it is in-sample by construction. The 'best 5' subset lost &minus;$9,641. The cross-market gap fade lost on all 9 versions.</p>""",
        verdict="Exploratory, requires forward testing. Combining picks diversified the risk but could not create an edge the single picks did not have.",
        lesson="Many small losers add up to one large loser. Diversification reduces noise; it cannot turn a zero edge into a positive one.",
    ),
]

ALSO_TESTED = [
    "Round numbers, Donchian channels, floor-pivot crosses and prior-day value area",
    "Session VWAP stretch fades",
    "Opening gaps, economic release minutes and fixed-clock session moves",
    "London gold fix and COMEX settlement, FX fix on Euro FX micros",
    "Metals late-day reversal and MNQ first-30-minute fade",
    "Volatility regime filters (GARCH) on existing picks",
    "AI time-series forecast filters (Kronos, TiRex, Toto) as take-or-skip filters",
    "Position sizing rules: anti-martingale, equity steps, percent risk, Kelly-style",
]


PAPER_SLUGS = {f["slug"] for f in FAMILIES if f.get("paper")}


LOSS = re.compile(r"&minus;|\blost\b|\blose\b|\bloses\b|\bloss|negative|fail|loser|losing|no better|zero-edge", re.I)
PICK_SLUGS = {p[3] for p in PICKS}


def has_results(slug):
    return slug in PICK_SLUGS or slug == "cross-market-portfolio" or any(x["slug"] == slug for x in tracker.STRATS)


def family_url(slug):
    """Explanations live in Research; results live in the Strategy Lab."""
    return f"/research/families/{slug}/"


def _plain(name):
    return name.replace("&amp;", "&")


PICK_WINDOW = f"In-sample + forward, {RECORD} · 1 contract · after costs"

# Short labels for the family card on the Strategy Lab page.
FAM_LABEL = {"orb-two-window": "ORB Two-Window", "metals-stretch": "Metals stretch fades", "initial-balance": "Initial Balance",
             "orb-imbalance": "ORB Imbalance", "orb-break-and-hold": "ORB Break and Hold", "index-book": "Index Book B3",
             "nightly-drift": "Nightly rule", "orb-overnight-bias": "ORB Overnight Bias",
             "study-candidates": "Study candidates"}
MKT_SHORT = {"Micro Gold": "Gold", "Micro Silver": "Silver", "Platinum": "Platinum", "Micro WTI Crude": "Crude Oil",
             "Micro Russell 2000": "Russell 2000", "Micro Nasdaq": "Nasdaq 100", "Micro Copper": "Copper",
             "Micro EUR/USD": "Euro", "Micro Dow": "Dow Jones", "Micro S&amp;P 500": "S&amp;P 500"}


def _fam_series(strats):
    """Daily equity over the whole record and distance below the running high, thinned to about 110 points (trough kept)."""
    d = _record(strats)
    eq = pk = 0.0
    out = []
    for x in d:
        eq += x[1]; pk = max(pk, eq)
        out.append([x[0], round(eq), round(eq - pk)])
    n = len(out)
    keep = set(range(0, n, max(1, n // 110))) | {n - 1, min(range(n), key=lambda i: out[i][2])}
    return [out[i] for i in sorted(keep)], _stats(d)


def family_card():
    """Family cards: one square card per family (equity line over a drawdown strip, headline net, four metrics),
    sortable from the pills, plus a wide "All families together" card. Combined from the same trade files as the table.
    Tapping a card filters the table below (PK_JS keys on .fm-row)."""
    fams = {}
    for p in PICKS:
        fams.setdefault(p[3], []).append(p)
    rows, series = [], {}
    for sl, ps in fams.items():
        sr, (t, w, pf, net, dd) = _fam_series([_BY_NAME[p[0].replace("&amp;", "&")] for p in ps])
        mk = " &middot; ".join(dict.fromkeys(MKT_SHORT.get(p[1], p[1]) for p in ps))
        rows.append(dict(sl=sl, lab=FAM_LABEL.get(sl, sl), mk=mk, t=t, w=w, pf=pf, net=net, dd=dd, ratio=round(net / dd, 1) if dd else 0))
        series[sl] = sr
    sr, (t, w, pf, net, dd) = _fam_series([_BY_NAME[p[0].replace("&amp;", "&")] for p in PICKS])
    series["all"] = sr
    rows.sort(key=lambda r: -r["net"])

    def mets(r, cls="fm-ms"):
        return (f'<dl class="{cls}"><div><dt>Max drawdown</dt><dd>&minus;${r["dd"]:,}</dd></div>'
                f'<div><dt>Net / DD</dt><dd>{r["ratio"]:.1f}x</dd></div>'
                f'<div><dt>Win rate</dt><dd>{r["w"]:.1f}%</dd><span class="fm-bar"><i style="width:{r["w"]:.0f}%"></i></span></div>'
                f'<div class="fm-x"><dt>Profit factor</dt><dd>{r["pf"]:.2f}</dd></div></dl>')

    body = "".join(f'''<div class="fm-row fm-card" role="button" tabindex="0" aria-pressed="false" data-fam="{r["sl"]}" data-label="{r["lab"]}" data-name="{r["lab"]}" data-net="{r["net"]}" data-dd="{r["dd"]}" data-ratio="{r["ratio"]}" data-w="{r["w"]}" data-pf="{r["pf"]}" data-t="{r["t"]}">
  <div class="fm-nm"><b>{r["lab"]}</b><small class="fm-mk">{" ".join(f"<i>{m}</i>" for m in r["mk"].split(" &middot; "))}</small></div>
  <div class="fm-hl"><small>Net after costs</small><b>{_usd(r["net"])}</b></div>
  <span class="fm-cv" data-s="{r["sl"]}"><svg aria-hidden="true"></svg></span>
  {mets(r)}
  <div class="fm-ft"><span>{r["t"]:,} trades</span><em class="fm-flt">Filtering the table</em><a href="{family_url(r["sl"])}">How it works</a></div>
</div>''' for r in rows)
    tot = dict(net=net, dd=dd, ratio=round(net / dd, 1), w=w, pf=pf, t=t)
    sort = "".join(f'<button type="button" data-k="{k}" aria-pressed="{"true" if k == "net" else "false"}">{lab}</button>'
                   for k, lab in [("net", "Net"), ("dd", "Max drawdown"), ("ratio", "Net / DD"), ("w", "Win rate"), ("pf", "PF")])
    return f'''<figure class="fm">
  <figcaption class="fm-cap"><span class="fm-win">{PICK_WINDOW}</span><span class="fm-tag">Exploratory &middot; requires forward testing</span>
    <span class="fm-sort" role="group" aria-label="Sort families"><small>Sort</small>{sort}</span></figcaption>
  <div class="fm-rows">{body}</div>
  <div class="fm-tot"><div class="fm-nm"><b>All families together</b><small>One contract each, combined</small></div>
    <div class="fm-hl"><small>Net after costs</small><b>{_usd(net)}</b></div>
    <span class="fm-cv" data-s="all"><svg aria-hidden="true"></svg></span>
    {mets(tot, "fm-ms fm-ms-w")}<span class="fm-tt">{t:,} trades</span></div>
  <p class="fm-key"><span><i class="k-eq"></i>Cumulative net after costs</span><span><i class="k-dd"></i>Below the previous high</span><span>Each chart has its own scale. Tap a family to filter the table below.</span></p>
  <script type="application/json" id="fm-data">{json.dumps(series, separators=(",", ":"))}</script>
</figure>
<script src="/assets/family-card.js" defer></script>'''


def picks_overview():
    t = PICKS_TOTAL
    href = lambda p: f"/research/backtested/{p[3]}/"
    nd = sorted(PICKS, key=lambda p: -p[7])
    return f"""
  <div class="lab-h"><span class="eyebrow">Overview</span><h2>The whole record, <span class="gold">all strategies combined.</span></h2></div>
  <div class="stats reveal">
    <div><b>{len({p[1] for p in PICKS})}</b><span>futures markets with results</span></div>
    <div><b>{t[0]:,}</b><span>trades across all of them</span></div>
    <div><b>{t[1]:.1f}%</b><span>combined win rate</span></div>
    <div><b>{t[2]:.2f}</b><span>combined profit factor</span></div>
  </div>
  <div class="lab-h lab-h2"><span class="eyebrow">Breakdown</span><h2>Results <span class="gold">by family.</span></h2><p>The same record split by approach. Tap a family to see only its strategies in the table below.</p></div>
  {family_card()}
"""


PAPER_NOTE = ('<p class="paper-note">Included in the public research paper '
              '<a href="/research/profitable-backtests/">Do Profitable Backtests Survive?</a></p>')


def _shot(p):
    """Sample-trade chart (real 15m bars, most recent trade in the study) for the paper candidates."""
    if p[3] not in PAPER_SLUGS:
        return ""
    f = p[0].replace("&amp;", "and").lower().replace(" ", "-")
    if not os.path.exists(os.path.join(ROOT, "assets", "bt", f + ".webp")):
        return ""
    return (f'<img class="pc-shot" src="/assets/bt/{f}.webp" alt="{p[0]}: most recent trade in the study on a 15-minute chart" '
            'width="960" height="492" loading="lazy" decoding="async">')


def pick_cards(slug):
    cards = []
    for p in PICKS:
        if p[3] != slug:
            continue
        cards.append(f"""<div class="pick-card">
  <div class="pc-head"><b>{p[0]}</b><span>{p[1]} · {p[2]} chart</span></div>
  {PAPER_NOTE if p[3] in PAPER_SLUGS else ""}{_shot(p)}
  {split_bar(p[5])}
  <dl class="pc-k">
    <div><dt>Profit factor</dt><dd>{p[6]:.2f}</dd></div>
    <div><dt>Trades</dt><dd>{p[4]:,}</dd></div>
    <div><dt>Net after costs</dt><dd>{_usd(p[7])}</dd></div>
    <div><dt>Max drawdown</dt><dd>${p[8]:,}</dd></div>
  </dl>
</div>""")
    return f'<div class="pick-cards">{"".join(cards)}</div>' if cards else ""


def stage_of(slug):
    if slug == "noise-area":
        return 4
    if slug in PICK_SLUGS or slug == "cross-market-portfolio":
        return 3
    return 2
RESEARCH_VERDICT = ("Research note. Results from this study are not published as a strategy. "
                    "Any version of it requires forward testing before real-money use.")
NEUTRAL_VERDICT = ("Research. The settings were picked on last year's data, so most of these results are in-sample; the forward weeks run on unchanged settings. "
                   "This requires forward testing before any real-money use. No result here is a promise.")


def family_view(f):
    """Results and verdict as published: research only, no pass/fail status (Khaled, 13 Nov 2026)."""
    if f["slug"] in PICK_SLUGS:
        return picks_table(f["slug"]), NEUTRAL_VERDICT, ""
    if f["slug"] == "cross-market-portfolio":
        return picks_table(), NEUTRAL_VERDICT, ""
    return "", RESEARCH_VERDICT, ""


def family_page(page, f, prev_f, next_f):
    """Research side: the idea, what was tested, where it stands. No numbers."""
    tested = "".join(f"<li>{t}</li>" for t in f["tested"] if not LOSS.search(t))
    _, verdict, lesson = family_view(f)
    nav = '<nav class="fam-nav" aria-label="More families">'
    nav += f'<a href="{family_url(prev_f["slug"])}"><span>Previous</span>{prev_f["name"]}</a>' if prev_f else "<span></span>"
    if next_f:
        nav += f'<a class="next" href="{family_url(next_f["slug"])}"><span>Next</span>{next_f["name"]}</a>'
    nav += "</nav>"
    res = (f'<a class="card fam-res reveal" href="/research/backtested/{f["slug"]}/"><h3>Last year\'s results</h3>'
           f'<p>Win rate, profit factor, net after costs and the results tracker.</p><span class="go">See the backtest</span></a>') if has_results(f["slug"]) else ""
    body = f"""
<header class="article-head"><div class="wrap">
  <a class="eyebrow" href="/research/#families" style="text-decoration:none">&larr; Strategy families</a>
  <div>{badge(f['status'])}</div>
  <h1>{f['name']}</h1>
  <p class="lede">{f['idea']}</p>
  <p class="meta">Markets: {f['markets']}<br>Scope: {f['scope']}</p>
  {PAPER_NOTE if f.get('paper') else ""}
</div></header>
<article class="prose rs">
  <h2>Where it stands</h2>
  {stepper(stage_of(f['slug']))}
  <h2>What was tested</h2>
  <ul>{tested}</ul>
  {res}
  <h2>Status</h2>
  <div class="callout"><p>{badge(f['status'])}</p><p>{verdict}</p></div>
  {f"<h2>Lesson</h2><p>{lesson}</p>" if lesson else ""}
  {nav}
  <p class="note">{NFA} See the <a href="/research/method/">method</a> for how every test is run and judged.</p>
</article>
"""
    desc = f"{f['name']}: the idea, the markets and what was tested. {STATUS[f['status']][0]}."
    return page(family_url(f["slug"]), f["name"], desc, "/research/", body)


def result_page(page, f):
    """Backtested side: results, charts and tracker only. Explanations link back to Research."""
    results, _, _ = family_view(f)
    trk = tracker.card(f["slug"])
    body = f"""
<header class="article-head"><div class="wrap">
  <a class="eyebrow" href="/research/backtested/" style="text-decoration:none">&larr; Backtests</a>
  <h1>{f['name']}</h1>
  <p class="meta">Markets: {f['markets']} · <a href="{family_url(f['slug'])}">How it works</a></p>
  {PAPER_NOTE if f.get('paper') else ""}
</div></header>
<article class="prose rs">
  {f"<h2>Last year's results</h2>{pick_cards(f['slug'])}{results}<p class='note'>{COST_NOTE}</p>" if results else ""}
  {trk}
  <div class="callout"><p>{NEUTRAL_VERDICT}</p></div>
  <p class="note">{NFA}</p>
</article>{tracker.data_tag() if trk else ""}
"""
    desc = f"{f['name']}: last year's backtest results after costs, in-sample. Research only; requires forward testing."
    return page(f"/research/backtested/{f['slug']}/", f["name"] + " backtest", desc, "/research/backtested/", body)


def families_block():
    groups = []
    for g in ["Opening range and session", "Price action and levels", "Trend and momentum", "Real but untradeable", "Portfolio"]:
        cards = "".join(f"""<a class="card fam reveal" href="{family_url(f['slug'])}">
  {badge(f['status'])}
  <h3>{f['name']}</h3>
  <p>{f['idea'].split('. ')[0].rstrip('.')}.</p>
  <span class="fam-mk">{f['markets']}</span>
</a>""" for f in FAMILIES if f["group"] == g)
        if cards:
            groups.append(f'<h3 class="grp">{g}</h3><div class="grid-3">{cards}</div>')
    also = "".join(f"<li>{a}</li>" for a in ALSO_TESTED)
    return f"""<h2 class="grp" id="families">Strategy families</h2>
  <p class="lede" style="max-width:760px">Every family the desk has researched: the idea, the markets and what was tested.</p>
  {"".join(groups)}
  <h2 class="grp">Also researched</h2>
  <div class="prose" style="margin:0;padding:0;max-width:860px"><ul>{also}</ul></div>"""


# ---------------------------------------------------------------------------------------------------------------
def research_index(page):
    body = f"""
<section class="page-head"><div class="wrap">
  <span class="eyebrow">Research desk</span>
  <h1>Research, tested <span class="gold">in the open.</span></h1>
  <p class="lede">The rules and the method behind each strategy. Results are in <a href="/research/backtested/">Backtests</a>. Everything here is research and requires forward testing. Nothing here is a strategy to follow or a promise of results.</p>
</div></section>

<section style="padding-top:12px"><div class="wrap">
  {studies.feature()}
  <div class="stats reveal">
    <div><b>1</b><span>contract per backtest, after fees and slippage</span></div>
    <div><b>{len(FAMILIES)}</b><span>strategy families written up here</span></div>
    <div><b>10</b><span>futures markets, 1-minute data</span></div>
    <div><b>1</b><span>desk idea in forward testing, next to the 37 variants of the study</span></div>
  </div>
  <div class="callout" style="margin-top:28px;max-width:860px"><p><strong>How to read this.</strong> Last year's numbers come from the year the settings were picked on, so they are in-sample. Every strategy here requires forward testing on new data before any real-money use. One idea is <a href="/research/under-observation/">in forward testing now</a>.</p></div>
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="grid-2">
    <a class="card reveal" href="/research/method/"><div class="icon">{ICON_SCALE}</div><h3>Method</h3><p>Two tracks, one gate. How ideas are explored, locked and judged, and why a 75% win rate is never the goal.</p><span class="go">Read the method</span></a>
    <a class="card reveal" href="/research/under-observation/"><div class="icon">{ICON_BOOK}</div><h3>In forward testing</h3><p>Noise-area momentum on MNQ, logged on new data with no changes to the rules.</p><span class="go">Read the note</span></a>
  </div>
  {families_block()}
  <p class="note" style="margin-top:28px;max-width:860px">{NFA} Market data comes from a licensed 1-minute futures feed and is not redistributed here; only rules, methods and summary results are published.</p>
</div></section>
"""
    return page("/research/", "Research", "A public futures research record: method and backtested strategies with last year's results after costs. All research, requiring forward testing.", "/research/", body)


def graveyard(page):
    body = f"""
<section class="page-head"><div class="wrap">
  <a class="eyebrow" href="/research/" style="text-decoration:none">&larr; Research</a>
  <h1><span class="gold">Backtests.</span></h1>
  <p class="lede">Last year's results after costs, labelled in-sample. Research only; every strategy requires forward testing. How each one works is in <a href="/research/#families">Research</a>.</p>
</div></section>
<section style="padding-top:12px"><div class="wrap">
  {picks_overview()}
  {picks_list()}
  {tracker.card()}
  <p class="note">{COST_NOTE} {NFA}</p>
</div></section>
{tracker.data_tag()}
"""
    return page("/research/backtested/", "Backtests", "Last year's backtest results after costs for futures strategies, with charts and a results tracker. In-sample research; requires forward testing.", "/research/backtested/", body)


def method(page):
    body = f"""
<header class="article-head"><div class="wrap">
  <a class="eyebrow" href="/research/" style="text-decoration:none">&larr; Research</a>
  <h1>Method: two tracks, one gate.</h1>
  <p class="lede">Most backtests are built to look good. This process is built to find out whether an idea survives data it has never seen, after real costs.</p>
  <p class="meta">Updated {RESEARCH_UPDATED}</p>
</div></header>
<article class="prose rs">
  <h2>The path every idea takes</h2>
  {pipeline([("Explore", "Last 12 months. Grid searches allowed. Labelled in-sample."),
             ("Three cheap checks", "Gross both ways, random-direction null, walk-forward."),
             ("Pre-register", "Rules written, hashed and committed before the test."),
             ("Out-of-sample test", "Run once on four earlier years it was never tuned on."),
             ("Validator gate", "A separate reviewer decides the status."),
             ("Forward test", "Logged on new data with the rules unchanged.")])}
  {timeline([("Out-of-sample window · 4 years", (2021, 10), (2025, 10), "frozen"),
             ("Explore · 12 months", (2025, 10), (2026, 10), "explore"),
             ("Forward", (2026, 10), (2027, 4), "forward")],
            (2021, 10), (2027, 4), marks=[("22 Oct 2025", (2025, 10)), ("22 Oct 2026", (2026, 10))],
            title="Which data each step uses", sub="Windows never overlap, so a test never sees the data an idea was tuned on.")}
  <h2>Track 1: explore</h2>
  <p>New ideas are explored on the most recent 12 months (22 Oct 2025 to 21 Oct 2026). Grid searches are allowed here, and anything found here is labelled <strong>in-sample</strong>. An in-sample result is a hypothesis, never evidence, because the best of thousands of settings will always look good on the data it was picked from.</p>
  <p>Before an idea moves on, it has to pass three cheap checks:</p>
  <ul>
    <li><strong>Gross check, both directions.</strong> The raw signal is measured before costs, on the real side and on the flipped side. If both lose before costs, the idea stops.</li>
    <li><strong>Random-direction null.</strong> The whole search is rerun many times with random trade directions, using the same times, stops and costs. The real pick has to beat at least 95% of these random picks. This one check caught every over-fitted strategy on this desk.</li>
    <li><strong>Walk-forward.</strong> Pick the best setting on the first half of the window, then trade it unchanged on the second half.</li>
  </ul>

  <h2>Track 2: confirm on unseen data</h2>
  <p>The rules are written down, hashed and committed before the test (pre-registration). They are then run <strong>once</strong> on four earlier years, 22 Oct 2021 to 21 Oct 2025, that the idea was never tuned on. Nothing is changed after the result. If it fails, that window is spent for that idea.</p>

  <h2>The Validator gate</h2>
  <p>A separate reviewer role decides the verdict. The researcher who built the idea does not. The gate checks:</p>
  <ul>
    <li><strong>Independent rebuild.</strong> Trades are rebuilt from raw bars with separate code and must match.</li>
    <li><strong>Holm correction.</strong> When several versions are tested together, the significance bar is raised so one lucky version cannot pass.</li>
    <li><strong>Minimum meaningful effect and power,</strong> set before the run. An edge too small to cover costs and the risk budget does not count, even if it is statistically real.</li>
    <li><strong>Cost stress.</strong> 2x and 3x slippage, and fees +50%.</li>
    <li><strong>Year-by-year consistency</strong> and both unseen sub-periods positive.</li>
    <li><strong>Concentration.</strong> The best 10 days may not carry more than half the profit.</li>
    <li><strong>Placebo controls.</strong> Level-based ideas are rerun on fake levels; confluence ideas on fake zones.</li>
  </ul>
  <p>Verdicts are <strong>PASS</strong>, <strong>EXPLORATORY</strong> (requires forward testing) or <strong>INSUFFICIENT EVIDENCE</strong> (when the test did not have enough trades to rule an edge out). No idea has received a PASS.</p>

  <h2>Acceptance: a separate, later filter</h2>
  <p>Even a PASS would still have to meet the desk's practical limits before it could be considered. These limits are a filter at the end, <strong>never a research target</strong>:</p>
  <table><thead><tr><th>Rule</th><th>Limit</th></tr></thead><tbody>
    <tr><td>Win rate</td><td>at least 75%</td></tr>
    <tr><td>Max drawdown, 1 contract</td><td>$2,000</td></tr>
    <tr><td>Profit target</td><td>$3,000</td></tr>
    <tr><td>Trading hours</td><td>01:00 to 22:00 GMT+3, flat by the end, no overnight holds</td></tr>
    <tr><td>Size in tests</td><td>1 micro (1 contract for platinum), no compounding</td></tr>
  </tbody></table>
  <div class="callout"><p><strong>Why the 75% win-rate bar is never optimised for.</strong> When the random-direction pipeline was run, its own best picks showed 77 to 92% win rates on 12 months. A high win rate with a small target is what a search produces by default. Ranking on win rate selects luck.</p></div>

  <h2>Costs used in every test</h2>
  <p>Fees per round turn plus one tick of slippage on each side for market and stop orders. Limit orders need price to trade one tick through before they count as filled.</p>
  {hbars(sorted([("MGC", 3.92, None, "Micro gold"), ("MES", 3.72, None, "Micro S&amp;P 500"), ("MNQ", 2.22, None, "Micro Nasdaq-100"),
                 ("MYM", 2.22, None, "Micro Dow"), ("M2K", 2.22, None, "Micro Russell"), ("SIL", 12.72, None, "Micro silver"),
                 ("PL", 14.32, None, "Platinum"), ("MCL", 3.72, None, "Micro crude"), ("MHG", 4.42, None, "Micro copper"),
                 ("M6E", 3.50, None, "Micro EUR/USD")], key=lambda r: -r[1]),
         "Base cost of one round trip", "Fee plus one tick of slippage each side, per contract. Every result on this site is after this cost.", unit="", fmt="${:.2f}")}
  <table><thead><tr><th>Market</th><th>Tick value</th><th>Fee per round turn</th><th>Base round trip</th></tr></thead><tbody>
    <tr><td>MGC micro gold</td><td>$1.00</td><td>$1.92</td><td>$3.92</td></tr>
    <tr><td>MES micro S&amp;P 500</td><td>$1.25</td><td>$1.22</td><td>$3.72</td></tr>
    <tr><td>MNQ micro Nasdaq-100</td><td>$0.50</td><td>$1.22</td><td>$2.22</td></tr>
    <tr><td>MYM micro Dow</td><td>$0.50</td><td>$1.22</td><td>$2.22</td></tr>
    <tr><td>M2K micro Russell</td><td>$0.50</td><td>$1.22</td><td>$2.22</td></tr>
    <tr><td>SIL micro silver</td><td>$5.00</td><td>$2.72</td><td>$12.72</td></tr>
    <tr><td>PL platinum</td><td>$5.00</td><td>$4.32</td><td>$14.32</td></tr>
    <tr><td>MCL micro crude</td><td>$1.00</td><td>$1.72</td><td>$3.72</td></tr>
    <tr><td>MHG micro copper</td><td>$1.25</td><td>$1.92</td><td>$4.42</td></tr>
    <tr><td>M6E micro EUR/USD</td><td>$1.25</td><td>$1.00</td><td>$3.50</td></tr>
  </tbody></table>
  <p class="note">Slippage of one tick is a convention, not a measurement. Current fee rates are applied to older years.</p>

  <h2>Data</h2>
  <p>1-minute bars for ten CME Globex futures markets, from a licensed data vendor, checked against TradingView. Contracts roll to the daily volume leader. The licence does not allow redistribution, so no raw data is published here, only rules and summary results.</p>

  <p class="note">{NFA}</p>
</article>
"""
    return page("/research/method/", "Research method", "How the Badr Edge research desk tests futures strategies: explore, pre-register, test, validate. Costs, nulls, Holm correction and acceptance rules.", "/research/", body)


def lessons(page):
    items = [
        ("In-sample optimisation fools you", "The best opening range and Initial Balance picks made +$89,458 together on the year they were chosen from, with a $1,549 drawdown and a 75.5% win rate. On four earlier years they lost &minus;$31,794 with a $34,196 drawdown. Search hard enough on one year and something will always look great on that year.", "/research/backtested/cross-market-portfolio/"),
        ("Run the random-direction null first", "Rerun the whole search with random directions. If your best pick does not beat 95% of the random picks, it was selected by luck. This check caught every over-fitted strategy on the desk; simple replication checks caught none of them.", "/research/method/"),
        ("The limit fill-bar artifact", "A backtest that fills a limit order and hits the target on the same bar is counting a trade that may never have happened. Early high-win-rate, small-target results came from this. Now the target only counts from the bar after the fill, and any high win rate with a small target is treated as a bug until it is replicated.", None),
        ("Drawdown caps must allow 'no pick'", "A risk limit is a hard filter. When nothing fits under the $2,000 drawdown cap, the answer is no strategy, not the closest one. A soft cap once let a pick through with a $3,763 drawdown.", None),
        ("Costs exceed gross edge on most retail setups", "Many popular setups make between $0.10 and $2 per trade before costs. A micro contract round trip costs $2.20 to $3.90 here. Compare average gross profit per trade with the round-trip cost before anything else, and flag anything under about twice the cost.", "/research/backtested/ema-vwap-momentum/"),
        ("Effects decay", "The published first-half-hour to last-half-hour momentum effect measured +0.15 in 2021, +0.07 in 2022, about zero in 2023 and negative since 2024. A paper's full-period average can hide an effect that has already gone.", "/research/backtested/intraday-momentum/"),
        ("A high win rate is not an edge", "One Initial Balance pick kept a 76% win rate on unseen years and still lost $2,733. Small targets win often; a few full stops take it back. Never rank on win rate.", "/research/backtested/initial-balance/"),
        ("Check both directions before costs", "If the real side and the flipped side both lose before costs, no filter, exit or sizing rule will rescue the idea. Key-level retests failed this on 36 of 36 groups.", "/research/backtested/key-level-retests/"),
        ("Use placebos for levels and confluence", "Fake levels, fake strikes and shifted zones did as well as the real ones for volume profile and options walls. Ablations (removing one part at a time) are not enough.", "/research/backtested/volume-profile/"),
        ("Sizing scales risk, not edge", "Fixed size, percent risk, equity steps, anti-martingale and Kelly-style rules all left the net per contract about the same. Streak-based rules were worse than fixed size, and percent-risk sizing loaded up on the worst, narrow-stop trades.", None),
        ("Watch concentration", "When the best 10 days carry most of the profit, the result describes those days. The closest lead on this desk has 98% of its profit in its top 10 days.", "/research/under-observation/"),
        ("Low-frequency ideas run out of power", "An idea that trades about once a week cannot be confirmed or rejected on a few years of data. Calculate the power before the test, and close the idea honestly as 'insufficient evidence' when it is too low.", None),
        ("Combining weak strategies doesn't create an edge", "Diversification smooths noise but cannot turn many zero-edge strategies into one positive edge. Many small losers made one large loser.", "/research/backtested/cross-market-portfolio/"),
        ("Fixed-clock rules change with the seasons", "Rules on fixed GMT+3 times shift by an hour against New York when US daylight saving changes. The noise-area lead made about $23 per trade in summer and about $2 in winter.", None),
    ]
    cards = ""
    for i, (h, p, link) in enumerate(items, 1):
        more = f' <a href="{link}">See the evidence</a>.' if link else ""
        cards += f'<div class="lesson reveal"><span class="ln">{i:02d}</span><div><h3>{h}</h3><p>{p}{more}</p></div></div>'
    body = f"""
<section class="page-head"><div class="wrap" style="max-width:860px">
  <a class="eyebrow" href="/research/" style="text-decoration:none">&larr; Research</a>
  <h1>Lessons from <span class="gold">the failures.</span></h1>
  <p class="lede">What months of tests with no validated edge taught. Each one changed how the next test was run.</p>
</div></section>
<section style="padding-top:12px"><div class="wrap" style="max-width:860px">
  <div class="lessons">{cards}</div>
  <p class="note" style="margin-top:32px">{COST_NOTE} {NFA}</p>
</div></section>
"""
    return page("/research/lessons/", "Research lessons", "Lessons from a futures research desk with no validated edge: over-fitting, fill artifacts, costs, placebo tests and effect decay.", "/research/", body)


def under_observation(page):
    body = f"""
<header class="article-head"><div class="wrap">
  <a class="eyebrow" href="/research/" style="text-decoration:none">&larr; Research</a>
  <div>{badge('observe')}</div>
  <h1>Noise-area momentum on MNQ</h1>
  <p class="lede">A published academic rule, tested exactly as written on MNQ in New York hours. It is research, it is not validated, and it is now being logged on new data with no changes.</p>
  <p class="meta">Market: MNQ, New York hours · Updated {RESEARCH_UPDATED}</p>
</div></header>
<article class="prose rs">
  <h2>Where it stands</h2>
  {stepper(4)}
  {timeline([("Out-of-sample test · Jul 2023 to Oct 2026", (2023, 7), (2026, 10), "frozen"),
             ("Forward log", (2026, 10), (2027, 10), "forward")],
            (2023, 7), (2027, 10), marks=[("Forward log starts 22 Oct 2026", (2026, 10))],
            title="Test windows", sub="The forward log runs on new data only. Around a year of it is needed before it is judged again.")}
  <h2>The rule</h2>
  <p>This is the published rule from Zarattini, Aziz and Barbon (2024), tested exactly as written with nothing tuned:</p>
  <ul>
    <li>For each minute of the New York session, measure the average absolute move from the open over the previous 14 sessions. That builds a 'noise area' band around the open.</li>
    <li>Every half hour from 10:00 to 15:30 New York time, be long if price is above the band and above session VWAP, short if below both, and flat otherwise.</li>
    <li>Flat by 22:00 GMT+3 at the latest. One micro contract, no leverage scaling.</li>
  </ul>

  <h2>The out-of-sample test</h2>
  <p>Rules were written and hashed before the run. It was run once on July 2023 to October 2026, a window never used for this rule.</p>
  <table><thead><tr><th>Measure</th><th>MNQ</th></tr></thead><tbody>
    <tr><td>Trades</td><td>590</td></tr>
    <tr><td>Net after costs</td><td>+$9,884</td></tr>
    <tr><td>Net per trade</td><td>+$16.75</td></tr>
    <tr><td>Win rate</td><td>42%</td></tr>
    <tr><td>Max drawdown (closed trades)</td><td>$2,615</td></tr>
    <tr><td>Per trade at 2x slippage</td><td>+$15.75</td></tr>
  </tbody></table>

  <h2>Why it needs forward testing</h2>
  <div class="gauges">
    {gauge(0.0135, 0.0125, "Multiple-testing p-value", "{:.4f}", "Needs to be at or below the desk's bar.")}
    {gauge(2615, 2000, "Max drawdown, 1 micro", "${:,.0f}", "Needs to be at or below the desk's limit.")}
  </div>
  <ul>
    <li><strong>Statistics.</strong> It sits just short of the desk's strict multiple-testing bar (p = 0.0135 against 0.0125).</li>
    <li><strong>Concentration.</strong> A small number of days carried most of the profit.</li>
    <li><strong>Drawdown.</strong> $2,615 for one micro, above the desk's $2,000 limit.</li>
    <li><strong>Seasonality.</strong> Results differ between summer and winter, because the fixed GMT+3 exit moves against New York time.</li>
  </ul>
  <div class="callout"><p><strong>Status: in forward testing.</strong> This is research, not a recommendation and not a signal. No result here is a promise.</p></div>

  <h2>What happens next</h2>
  <p>The same rule is logged on new data from 22 October 2026, with no changes. A handful of weeks proves nothing either way: at roughly 180 trades a year, one year of new data alone cannot settle it. The plan is to pool new data with the out-of-sample window and re-judge it under the same pre-registered rules.</p>

  <p class="note">{COST_NOTE}</p>
  <p class="note">{NFA}</p>
</article>
"""
    return page("/research/under-observation/", "In forward testing: noise-area MNQ", "Noise-area momentum on MNQ: a published rule tested as written, now in forward testing on new data.", "/research/", body)


ICON_SCALE = ICON_STONE = ICON_BOOK = ""


def build_all(page, icons):
    global ICON_SCALE, ICON_STONE, ICON_BOOK
    ICON_SCALE = icons["scale"]
    ICON_BOOK = icons["book"]
    ICON_STONE = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                  'stroke-linejoin="round"><path d="M6 21V10a6 6 0 0 1 12 0v11"/><path d="M4 21h16M12 9v6M9.5 12h5"/></svg>')
    built = [research_index(page), method(page), graveyard(page), under_observation(page)]
    for i, f in enumerate(FAMILIES):
        built.append(family_page(page, f, FAMILIES[i - 1] if i else None, FAMILIES[i + 1] if i + 1 < len(FAMILIES) else None))
        if has_results(f["slug"]):
            built.append(result_page(page, f))
    return built
