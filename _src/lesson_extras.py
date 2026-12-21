"""Second and third drawings for each homepage lesson (panels 2 and 3 of the card).

EXTRA[i] = ((drawing, caption), (drawing, caption)) for lesson i in lessons.LESSONS.
Same 360 x 120 canvas and colour code as lesson_art.py. Numbers in a drawing are the
lesson's own numbers or plain arithmetic on them; anything else is marked "example".
"""
import math
import random

from lesson_art import (W, H, _f, line, poly, rect, dot, ring, txt, walk, splits, budget,
                        fan, plan_outcome, before_click)


# ---- small building blocks ------------------------------------------------------

def ledger(rows, total=None):
    """Label on the left, signed value on the right, optional total under a rule."""
    s, y = "", 24
    for lab, val, c in rows:
        s += txt(70, y, lab) + txt(290, y, val, "l" + c if c != "f" else "l", "end"); y += 20
    if total:
        lab, val, c = total
        s += line(70, y - 8, 290, y - 8, "f") + txt(70, y + 8, lab, "l" + c) + txt(290, y + 8, val, "l" + c, "end")
    return s


def boxes(parts):
    """A sum written as boxes: [("$300", "risk", "g"), "÷", ...]."""
    s, x = "", 14
    for p in parts:
        if isinstance(p, str):
            s += txt(x + 8, 62, p, "l", "middle"); x += 16
            continue
        big, small, c = p
        w = max(92, len(big) * 9 + 20)
        s += rect(x, 40, w, 34, "q", 5)
        s += txt(x + w / 2, 62, big, "l" + c if c in "gtr" else "l", "middle") + txt(x + w / 2, 90, small, "l", "middle")
        x += w + 4
    return s


def hb(items, fmt=None, x0=118, wmax=170):
    """Horizontal bars with a custom value label: (label, value, colour, text)."""
    s, mx = "", max(abs(v) for _, v, _, _ in items) or 1
    n = len(items); step = min(26, 100 / n)
    for k, (lab, v, c, t) in enumerate(items):
        y = 12 + k * step + (100 - n * step) / 2
        w = max(3, wmax * abs(v) / mx)
        s += txt(x0 - 8, y + 11, lab, anchor="end") + rect(x0, y, w, 14, c) + txt(x0 + w + 6, y + 11, t, "l" + c if c in "gtr" else "l")
    return s


def vb(items, base=96, k=1.0, x0=40, gapx=None, labels=True):
    """Vertical bars from a base line: (label, value, colour, text on top)."""
    n = len(items); gapx = gapx or (280 / n)
    k = min(k, 56 / max(v for _, v, _, _ in items))
    s = line(16, base, 344, base)
    for j, (lab, v, c, t) in enumerate(items):
        x = x0 + j * gapx
        s += rect(x, base, 26, -v * k, c)
        if t:
            s += txt(x + 13, base - v * k - 6, t, "l" + c if c in "gtr" else "l", "middle")
        if labels and lab:
            s += txt(x + 13, base + 14, lab, anchor="middle")
    return s


def hlevels(rows, x0=24, x1=250):
    """Horizontal levels with labels: (y, label, value, colour, dashed)."""
    s = ""
    for y, lab, val, c, d in rows:
        s += line(x0, y, x1, y, c, dash=d) + txt(x0, y - 5, lab, "l" + c if c in "gtr" else "l") + txt(x1 + 8, y + 4, val, "l" + c if c in "gtr" else "l")
    return s


def checklist(rows, x=60, w=240):
    h = 14 + len(rows) * 19
    s = f'<rect class="la-f" x="{x}" y="{_f(60 - h / 2)}" width="{w}" height="{_f(h)}" rx="6" fill="none"/>'
    for k, (lab, ok) in enumerate(rows):
        y = 60 - h / 2 + 20 + k * 19
        s += txt(x + 16, y + 3, lab)
        if ok is True:
            s += f'<path class="la-t" d="M{x + w - 26},{_f(y - 1)} l3,3 l6,-7" fill="none"/>'
        elif ok is False:
            s += f'<path class="la-r" d="M{x + w - 26},{_f(y - 5)} l7,7 M{x + w - 19},{_f(y - 5)} l-7,7" fill="none"/>'
        elif ok:
            s += txt(x + w - 14, y + 3, ok, "lg", "end")
    return s


def arrow(x1, y1, x2, y2, c="g"):
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - 7 * math.cos(a - .5), y2 - 7 * math.sin(a - .5))
    p2 = (x2 - 7 * math.cos(a + .5), y2 - 7 * math.sin(a + .5))
    return (line(x1, y1, x2, y2, c) + f'<path class="la-{c}" d="M{_f(p1[0])},{_f(p1[1])} L{_f(x2)},{_f(y2)} L{_f(p2[0])},{_f(p2[1])}" fill="none"/>')


def steps(deltas, y0=30, x0=24, x1=336, k=1.0):
    P, y = [(x0, y0)], y0
    dx = (x1 - x0) / len(deltas)
    for j, d in enumerate(deltas):
        y -= d * k
        P.append((x0 + (j + 1) * dx, y))
    return P


def squares(n, x, y, c="g", per=10, size=10, gapx=14):
    return "".join(rect(x + (j % per) * gapx, y - (j // per) * gapx, size, size, c) for j in range(n))


# ---- the drawings, lesson by lesson ----------------------------------------------

def e0a():
    return ledger([("3 wins × $100", "+$300", "t"), ("1 loss × $400", "−$400", "r")], ("every 4 trades", "−$100", "r"))

def e0b():
    P = steps([10, 10, 10, -40] * 3, y0=40, k=1.2)
    return line(24, 40, 336, 40, "f", dash=True) + poly(P, "r") + txt(336, 14, "75% winners", anchor="end") + txt(336, P[-1][1] + 16, "equity still falls", "lr", "end")

def e1a():
    P = [(30 + d * 5.2, 104 - (d / (100 - d)) * 100 * .9) for d in range(0, 54, 2)]
    s = line(30, 104, 330, 104) + poly(P, "r")
    for d in (10, 25, 50):
        x, y = 30 + d * 5.2, 104 - (d / (100 - d)) * 100 * .9
        s += dot(x, y, "r", 3) + txt(x - 8, y + 4, f"+{_f(round(d / (100 - d) * 100, 1))}%", "lr", "end")
        s += txt(x, 117, f"−{d}%", anchor="middle")
    return s + txt(30, 14, "gain needed", "lr")

def e1b():
    s = line(16, 104, 344, 104)
    for j, (v, lab, c) in enumerate(((100, "$10,000", "q"), (50, "$5,000", "r"), (100, "$10,000", "q"))):
        x = 50 + j * 100
        s += rect(x, 104, 44, -v * .8, c) + txt(x + 22, 104 - v * .8 - 6, lab, anchor="middle")
    return s + txt(122, 46, "−50%", "lr", "middle") + txt(222, 46, "+100%", "lt", "middle")

def e2a():
    return boxes([("$300", "dollar risk", "g"), "÷", ("15 × $5", "stop × $/pt", "q"), "=", ("4", "contracts", "t")])

def e2b():
    return hb([("10-pt stop", 6, "g", "6 contracts"), ("15-pt stop", 4, "g", "4 contracts"), ("30-pt stop", 2, "g", "2 contracts")]) + txt(118, 116, "same $300 risk on MES")

def e3a():
    return hlevels([(22, "peak open profit", "$51,500", "t", False), (48, "closed at", "$50,200", "g", False),
                    (72, "floor now", "$49,500", "r", True), (100, "floor at start", "$48,000", "q", True)])

def e3b():
    return hb([("at the start", 2000, "q", "$2,000 room"), ("after the trade", 700, "r", "$700 room")]) + txt(118, 112, "closed green, less room")

def e5a():
    s = line(24, 60, 70, 60) + line(250, 60, 336, 60) + dot(40, 60, "r", 5) + txt(40, 44, "loss", "lr", "middle")
    s += rect(70, 50, 180, 20, "q", 4) + txt(160, 64, "10-minute pause", "l", "middle")
    return s + dot(290, 60, "g", 5) + txt(290, 44, "next decision", "lg", "middle") + txt(160, 96, "no new order in this box", anchor="middle")

def e5b():
    s = txt(20, 30, "chasing") + txt(20, 84, "paused")
    for j, n in enumerate((1, 2, 3, 4)):
        s += "".join(rect(100 + j * 60 + q * 12, 18, 10, 18, "r" if j else "q") for q in range(n))
        s += rect(100 + j * 60, 72, 10, 18, "q")
    return s + txt(100, 112, "size per trade after a loss")

def e6a():
    return ledger([("4 wins × $300", "+$1,200", "t"), ("6 losses × $150", "−$900", "r")], ("every 10 trades", "+$300", "t"))

def e6b():
    x = lambda w: 30 + (w - .2) * 1000
    y = lambda e: 70 - e * .5
    P = [(x(w / 100), y(450 * w / 100 - 150)) for w in range(20, 52, 2)]
    s = line(30, 70, 330, 70) + poly(P, "g") + dot(x(1 / 3), 70, "q", 3) + txt(x(1 / 3), 88, "33%: zero", anchor="middle")
    return s + dot(x(.4), y(30), "t", 3.5) + txt(x(.4) + 8, y(30) + 4, "40%: +$30", "lt") + txt(30, 112, "win rate, same $300 / $150")

def e7a():
    return hb([("2% a trade", 18.3, "r", "−18.3%"), ("1% a trade", 9.6, "r", "−9.6%"), ("0.5% a trade", 4.9, "r", "−4.9%")]) + txt(118, 116, "after ten losses in a row")

def e7b():
    s = line(16, 104, 344, 104)
    for j, (v, lab, c) in enumerate(((50000, "start", "q"), (47556, "0.5% risk", "t"), (40854, "2% risk", "r"))):
        x = 60 + j * 100; h = (v - 30000) / 20000 * 80
        s += rect(x, 104, 44, -h, c) + txt(x + 22, 104 - h - 6, f"${v:,}", "l" + (c if c != "q" else "l")[0] if c != "q" else "l", "middle") + txt(x + 22, 117, lab, anchor="middle")
    return s

def e8a():
    s = ""
    for j, (m, a, b) in enumerate((("MES", "ES", "$5 · $50"), ("MNQ", "NQ", "$2 · $20"), ("MYM", "YM", "$0.50 · $5"), ("MGC", "GC", "$10 · $100"))):
        y = 22 + j * 24
        s += txt(40, y, m, "lg") + txt(90, y, a) + txt(150, y, b) + txt(300, y, "×10", "lt", "end")
    return s + txt(40, 116, "per point, micro · mini")

def e8b():
    return hb([("MGC", 100, "g", "$100"), ("MES", 50, "g", "$50"), ("MNQ", 20, "g", "$20"), ("MYM", 5, "g", "$5")]) + txt(118, 116, "10 points, one contract")

def e9a():
    P = [(30, 70), (70, 60), (110, 34), (150, 26), (190, 44), (230, 58), (290, 64)]
    s = poly(P, "g") + line(30, 104, 150, 104, "q", dash=True) + line(150, 88, 330, 88, "r", dash=True)
    s += line(30, 104, 290, 104, "t", dash=True) + line(290, 100, 330, 100, "t", dash=True)
    return s + txt(334, 84, "intraday", "lr", "end") + txt(334, 116, "end of day", "lt", "end") + dot(290, 64, "g", 3) + txt(290, 56, "close", "lg", "middle")

def e9b():
    return hb([("intraday", 700, "r", "$700 room"), ("end of day", 2000, "t", "$2,000 room")]) + txt(118, 112, "same trade, closed at $50,200")

def e10a():
    return hb([("1 MES, $50 risk", 100, "g", "+2R = $100"), ("10 MGC, $300 risk", 600, "g", "+2R = $600")], x0=140, wmax=120) + txt(140, 112, "different dollars, same result")

def e10b():
    s = vb([("−1R", 9, "r", ""), ("0", 3, "q", ""), ("+1R", 4, "t", ""), ("+2R", 5, "t", ""), ("+3R", 2, "t", "")], k=7, x0=60, gapx=52)
    return s + txt(60, 14, "example: trades by result in R")

def e11a():
    return vb([("planned", 30, "g", "1R"), ("after the move", 60, "r", "2R")], k=1.2, x0=90, gapx=130) + txt(330, 14, "risk on the trade", anchor="end")

def e11b():
    s = line(30, 60, 330, 60, "g") + txt(30, 52, "entry")
    s += line(30, 90, 150, 90, "q", dash=True) + arrow(90, 88, 90, 70, "t") + txt(30, 110, "toward entry: less risk", "lt")
    s += line(190, 90, 330, 90, "q", dash=True) + arrow(260, 92, 260, 112, "r") + txt(330, 110, "away: no", "lr", "end")
    return s

def e12a():
    xs = lambda r: 40 + (r - .5) * 100
    ys = lambda p: 108 - p * 1.4
    P = [(xs(r / 10), ys(100 / (1 + r / 10))) for r in range(5, 31)]
    s = line(40, 108, 300, 108) + poly(P, "g")
    for r in (.5, 1, 2):
        s += dot(xs(r), ys(100 / (1 + r)), "g", 3) + txt(xs(r) + 6, ys(100 / (1 + r)) - 4, f"{_f(round(100 / (1 + r), 1))}%", "lg")
    return s + txt(300, 118, "reward ÷ risk", anchor="end")

def e12b():
    return ledger([("4 wins × +2R", "+8R", "t"), ("6 losses × −1R", "−6R", "r")], ("10 trades at 1:2, 40% wins", "+2R", "t"))

def e13a():
    return vb([("planned", 40, "g", "10 ticks"), ("filled", 56, "r", "14 ticks")], k=1.2, x0=90, gapx=130) + txt(330, 14, "example: stop distance", anchor="end")

def e13b():
    rnd, s = random.Random(4), txt(20, 34, "quiet hour") + txt(20, 84, "at the release")
    for j in range(18):
        s += dot(130 + rnd.uniform(0, 30), 30 + rnd.uniform(-4, 4), "q", 3)
        s += dot(130 + rnd.uniform(0, 190), 80 + rnd.uniform(-4, 4), "r", 3)
    return s + txt(130, 112, "example: slippage past the stop")

def e14a():
    s = txt(20, 34, "GC") + txt(20, 84, "MGC")
    s += rect(80, 22, 240, 18, "r") + txt(326, 36, "$1,500")
    for j in range(10):
        s += rect(80 + j * 24, 72, 20, 18, "g" if j < 4 else "q")
    return s + txt(80, 112, "4 × $150 = $600, if the plan says $600")

def e14b():
    return hb([("$150", 1, "g", "1 MGC"), ("$450", 3, "g", "3 MGC"), ("$750", 5, "g", "5 MGC"), ("$1,500", 10, "q", "1 GC or 10 MGC")], x0=80, wmax=150)

def e15a():
    s = ""
    for j, (n, lab, c) in enumerate(((4, "$500 a trade", "r"), (10, "$200 a trade", "g"))):
        y0 = 22 + j * 52
        P = [(30, y0)]
        for q in range(n):
            x = 30 + (q + 1) * 280 / n
            P += [(x, y0 + q * 30 / n), (x, y0 + (q + 1) * 30 / n)]
        s += poly(P, c) + txt(30, y0 - 6, lab) + txt(340, y0 - 6, f"$0 after {n} losses", "l" + c, "end")
    return s

def e15b():
    return splits([("$500", .25), ("$200", .10)]) + txt(16, 100, "share of the $2,000 room per trade")

def e16a():
    return hb([("ORB", 1200, "t", "+$1,200"), ("IB break", 600, "t", "+$600"), ("fade", 900, "r", "−$900")]) + txt(118, 116, "example: P&amp;L sorted by setup tag")

def e16b():
    s = ""
    for j, (t, c) in enumerate((("setup: ORB", "g"), ("session: NY", "q"), ("mistake: late", "r"))):
        s += f'<rect class="la-{c if c != "q" else "f"}" x="{20 + j * 110}" y="46" width="102" height="26" rx="13" fill="none"/>' + txt(71 + j * 110, 63, t, "l" + c if c != "q" else "l", "middle")
    return s + txt(20, 96, "three tags on every trade")

def e17a():
    P = [(20, 24), (90, 44), (160, 64), (240, 84), (340, 100)]
    s = poly(P, "f")
    for (x, y), n in zip(P[1:4], (1, 2, 4)):
        s += squares(n, x - 6, y + 10, "r", per=4, size=8, gapx=10)
    return s + line(90, 44, 340, 66, "g", dash=True) + txt(340, 60, "average price", "lg", "end")

def e17b():
    return vb([("one entry", 20, "r", "−1R"), ("averaged down", 70, "r", "−3.5R")], k=1, x0=90, gapx=130) + txt(330, 14, "example: same stop, final loss", anchor="end")

def e18a():
    return splits([("$10", .5), ("$25", .2), ("$100", .05)]) + txt(16, 114, "target · share taken by $5 costs")

def e18b():
    return splits([("before", .5), ("after", .6)]) + txt(16, 100, "1:1, $25 target: win rate needed")

def e19a():
    s = rect(40, 30, 88, 24, "q") + txt(84, 46, "ES $500", "l", "middle")
    s += rect(132, 30, 88, 24, "q") + txt(176, 46, "NQ $500", "l", "middle")
    return s + line(40, 66, 220, 66, "r") + txt(130, 84, "$1,000 on one idea", "lr", "middle")

def e19b():
    return arrow(60, 90, 160, 30, "g") + arrow(80, 100, 180, 40, "t") + txt(170, 26, "ES") + txt(190, 46, "NQ", "lt") + txt(220, 90, "count as one")

def e20a():
    return boxes([("$400", "risk", "g"), "÷", ("$40", "20-pt stop", "q"), "=", ("10", "contracts", "t")])

def e20b():
    return boxes([("$400", "risk", "g"), "÷", ("$80", "40-pt stop", "q"), "=", ("5", "contracts", "t")])

def e21a():
    s = rect(30, 50, 300, 16, "q", 3) + rect(30, 50, 120, 16, "g", 3)
    return s + txt(30, 40, "best day $2,000") + txt(150, 86, "40%", "lg", "middle") + txt(330, 40, "$5,000 total", anchor="end") + txt(330, 86, "payout unlocks", "lt", "end")

def e21b():
    return hb([("$1,000 best", 2500, "g", "$2,500"), ("$2,000 best", 5000, "g", "$5,000"), ("$3,000 best", 7500, "g", "$7,500")]) + txt(118, 116, "total profit needed at 40%")

def e22a():
    rnd, s = random.Random(12), line(30, 30, 30, 104) + line(30, 104, 330, 104)
    for _ in range(26):
        s += dot(rnd.uniform(40, 320), 104 - rnd.uniform(4, 34), "t", 3)
    s += line(30, 64, 330, 64, "r", dash=True) + txt(330, 58, "stop", "lr", "end")
    return s + txt(34, 118, "example: winners' MAE stays far from the stop")

def e22b():
    s = ""
    for j, (mfe, ex) in enumerate(((80, 30), (60, 40), (90, 35), (50, 45))):
        y = 18 + j * 22
        s += rect(60, y, mfe * 2.6, 12, "q") + rect(60, y, ex * 2.6, 12, "t")
    return s + txt(60, 112, "teal: taken · grey: MFE left behind")

def e23a():
    s = ""
    for j in range(4):
        s += line(30, 26 + j * 14, 160 - (j % 2) * 30, 26 + j * 14, "q")
    s += line(26, 52, 166, 30, "r") + line(210, 46, 330, 46, "g") + txt(210, 36, "one line", "lg")
    return s + txt(30, 100, "rule with exceptions") + txt(210, 100, "rule you keep", "lt")

def e23b():
    s = txt(20, 34, "calm days") + txt(20, 84, "stressed days")
    for j in range(8):
        x = 140 + j * 24
        s += f'<path class="la-t" d="M{x},{30} l3,3 l6,-7" fill="none"/>'
        if j in (1, 4, 6):
            s += f'<path class="la-r" d="M{x},{76} l7,7 M{x + 7},{76} l-7,7" fill="none"/>'
        else:
            s += f'<path class="la-t" d="M{x},{80} l3,3 l6,-7" fill="none"/>'
    return s + txt(140, 112, "the days that count", "lr")


def e24a():
    s = ""
    for j, (n, lo, hi) in enumerate(((20, 30, 70), (100, 40, 60), (500, 46, 54))):
        y = 28 + j * 30
        X = lambda p: 120 + (p - 25) * 4
        s += txt(100, y + 4, f"{n} trades", anchor="end") + rect(X(lo), y - 6, (hi - lo) * 4, 12, "q") + line(X(50), y - 10, X(50), y + 10, "g")
        s += txt(X(hi) + 6, y + 4, f"{lo}–{hi}%")
    return s + txt(220, 118, "true 50%", "lg", "middle")

def e24b():
    s = line(20, 60, 340, 60, "g", dash=True)
    for k in range(10):
        rnd, w, P = random.Random(200 + k), 0, []
        for n in range(1, 101):
            w += rnd.random() < .5
            if n >= 4:
                P.append((20 + n * 3.2, 60 - (w / n - .5) * 160))
        s += poly(P, "q")
    return s + txt(20, 116, "running win rate settles slowly")

def e25a():
    return checklist([("max loss today", "3 losses"), ("written before", "the open"), ("then", "flat")])

def e25b():
    A = [(20, 30), (60, 46), (90, 40), (130, 62), (170, 56), (210, 80), (340, 80)]
    B = [(210, 80), (240, 92), (270, 88), (300, 104), (340, 112)]
    return poly(B, "r") + poly(A, "g") + txt(340, 74, "stopped", "lg", "end") + txt(300, 118, "chased", "lr", "end")

def e26a():
    return hb([("40-pt range", 2, "g", "20-pt stop: 2"), ("20-pt range", 4, "g", "10-pt stop: 4")], wmax=90) + txt(118, 112, "example: contracts, same $ risk")

def e26b():
    P = walk(31, 30, 20, 340, 50, 0, 9, 10, 110)
    s = line(20, 70, 340, 70, "r", dash=True) + poly(P, "q")
    for x, y in P:
        if y >= 70:
            s += dot(x, y, "r", 3)
    return s + txt(340, 116, "wide range, tight stop", "lr", "end")

def e27a():
    s = line(16, 30, 344, 30)
    for j in range(5):
        s += rect(36 + j * 60, 30, 30, 26, "r") + txt(51 + j * 60, 72, "−$400", "lr", "middle") + txt(51 + j * 60, 22, f"acct {j + 1}", anchor="middle")
    return s + txt(180, 104, "one signal, five losses", "l", "middle")

def e27b():
    return budget(((5, "$400 × 5 accounts"),)) + txt(30, 96, "= $2,000 on one day")

def e28a():
    P = walk(70, 16, 30, 330, 70, .4, 7, 20, 104)
    Q = [(x, 70 - (x - 30) * .12) for x, _ in P]
    return poly(P, "g") + poly(Q, "q", dash=True) + txt(330, Q[-1][1] - 8, "as remembered", anchor="end") + txt(330, 116, "as it was", "lg", "end")

def e28b():
    s = ""
    for j in range(3):
        y = 16 + j * 32
        s += txt(20, y + 16, f"trade {j + 1}") + f'<rect class="la-f" x="100" y="{y}" width="100" height="26" rx="3" fill="none"/>' + f'<rect class="la-f" x="216" y="{y}" width="100" height="26" rx="3" fill="none"/>'
        s += poly(walk(90 + j, 8, 106, 194, y + 13, .4, 3, y + 4, y + 22), "g") + poly(walk(95 + j, 8, 222, 310, y + 13, -.3, 3, y + 4, y + 22), "g")
    return s + txt(150, 118, "entry", anchor="middle") + txt(266, 118, "exit", anchor="middle")

def e29a():
    s = ""
    for k in range(20):
        x, y = 40 + (k % 10) * 28, 22 + (k // 10) * 30
        s += rect(x, y, 20, 20, "g" if k in (2, 7, 11, 16) else "q", 3)
    return s + txt(40, 98, "example month: setup on 4 days", "lg") + txt(40, 112, "grey: no setup, no trade")

def e29b():
    return vb([("planned", 40, "g", "4"), ("forced", 60, "r", "6")], k=1, x0=100, gapx=110) + txt(330, 14, "example: trades in a month", anchor="end")

def e30a():
    return hb([("50%, 100 trades", 6.5, "r", "6–7 in a row"), ("40%, 200 trades", 8.5, "r", "8–9 in a row"), ("size for", 10, "g", "10")], x0=130, wmax=140)

def e30b():
    return budget(((10, "$200 a trade"),)) + txt(30, 96, "$2,000 room ÷ 10: the streak fits")

def e31a():
    return checklist([("drawdown under 5%", "full size"), ("5% to 10%", "half"), ("over 10%", "stop and review")], x=40, w=280) + txt(40, 116, "example rule")

def e31b():
    d = [-1, -1, 1, -1, -1, -1, 1, -1]
    A = steps(d, y0=24, k=9)
    B = steps(d[:3] + [x * .5 for x in d[3:]], y0=24, k=9)
    return poly(A, "r") + poly(B, "t") + line(24 + 3 * 39, 14, 24 + 3 * 39, 112, "f", dash=True) + txt(336, A[-1][1] + 4, "full", "lr", "end") + txt(336, B[-1][1] - 6, "half", "lt", "end")

def e32a():
    s = rect(30, 44, 200, 26, "t", 3) + rect(230, 44, 40, 26, "r", 3) + rect(270, 44, 40, 26, "rr", 3)
    return s + txt(130, 90, "result", "lt", "middle") + txt(250, 36, "fees", "lr", "middle") + txt(290, 90, "slippage", "lr", "middle")

def e32b():
    return splits([("2 pts", .45), ("10 pts", .09)]) + txt(16, 100, "example: target share lost to costs")

def e33a():
    return vb([("$300 a day", 30, "t", "10 days"), ("$1,500 a day", 150, "r", "2 days")], k=.5, x0=90, gapx=130) + txt(330, 14, "$3,000 target", anchor="end")

def e33b():
    s = rect(30, 40, 300, 20, "q", 3) + rect(30, 40, 225, 20, "r", 3)
    return s + txt(30, 30, "risk on a $1,500 day") + txt(330, 80, "max loss", "lr", "end") + txt(30, 80, "one bad trade from the end", "lr")

def e34a():
    return checklist([("win rate", "%"), ("average win", "$"), ("average loss", "$"), ("rule breaks", "#")])

def e34b():
    s = ""
    for k in range(20):
        x, y = 40 + (k % 5) * 56, 20 + (k // 5) * 22
        s += rect(x, y, 44, 14, "g" if k % 5 == 4 else "q", 3)
    return s + txt(40, 114, "review on the last day of the week", "lg")

def e35a():
    return ledger([("−1R, plan followed", "good trade", "t"), ("+3R, plan broken", "bad trade", "r")]) + txt(70, 86, "the grade ignores the P&amp;L")

def e35b():
    return checklist([("trade 1 · −1R", True), ("trade 2 · +3R", False), ("trade 3 · +1R", True), ("trade 4 · −1R", True)])

def e36a():
    return vb([("in-sample", 70, "q", "tuned"), ("unseen data", 30, "t", "real")], k=1, x0=90, gapx=130) + txt(330, 14, "example result", anchor="end")

def e36b():
    s = rect(20, 46, 160, 24, "q", 3) + rect(184, 46, 40, 24, "g", 3) + rect(228, 46, 112, 24, "t", 3)
    return s + txt(100, 90, "tune", anchor="middle") + txt(204, 90, "lock", "lg", "middle") + txt(284, 90, "judge", "lt", "middle")

def e37a():
    P = [(20, 96), (180, 96), (196, 94), (204, 40), (214, 70), (240, 88), (340, 94)]
    return line(200, 10, 200, 110, "r", dash=True) + poly(P, "r") + txt(206, 24, "spread at the release", "lr") + txt(20, 88, "normal spread")

def e37b():
    s = txt(30, 62, "release ahead") + arrow(130, 58, 200, 34, "g") + arrow(130, 62, 200, 86, "t")
    return s + txt(208, 36, "plan covers it", "lg") + txt(208, 90, "flat before it", "lt")

def e38a():
    return checklist([("minimum trading days", None), ("payout window", None), ("buffer", None), ("cap", None)])

def e38b():
    s = line(30, 60, 330, 60, "f")
    for j, lab in enumerate(("profit", "min days", "window", "withdrawable")):
        x = 40 + j * 92
        s += dot(x, 60, "t" if j == 3 else "g", 5) + txt(x, 84 if j % 2 else 44, lab, "lt" if j == 3 else "l", "middle")
    return s

def e39a():
    s = txt(30, 30, "3 changes") + txt(30, 84, "1 change")
    for j in range(3):
        s += rect(120 + j * 26, 18, 20, 16, "q")
    s += txt(220, 30, "?") + rect(120, 72, 20, 16, "g") + txt(160, 84, "clear effect", "lg")
    return s

def e39b():
    s = line(30, 70, 330, 70, "f") + dot(40, 70, "g", 5) + txt(40, 54, "change", "lg", "middle")
    for j in range(30):
        s += dot(80 + j * 8, 70, "q", 2.2)
    return s + dot(330, 70, "t", 5) + txt(330, 54, "compare", "lt", "middle") + txt(180, 96, "enough trades in between", anchor="middle")

def e40a():
    return ledger([("10 trades × $4", "$40 a day", "r"), ("× 20 days", "", "f")], ("costs a month", "$800", "r"))

def e40b():
    s = line(20, 60, 340, 60, "f")
    for j in range(10):
        s += line(36 + j * 30, 50, 36 + j * 30, 70, "r")
    return s + txt(20, 96, "one day: ten small cuts", "lr")

def e41a():
    return checklist([("levels marked", True), ("plan for each level", True), ("news times", True), ("no plan, no trade", None)])

def e41b():
    s = rect(20, 46, 120, 24, "g", 3) + rect(140, 46, 200, 24, "q", 3)
    return s + txt(80, 90, "quiet: prepare", "lg", "middle") + txt(240, 90, "session: execute", anchor="middle")

def e42a():
    return hb([("5 in a row", 32, "r", "1 in 32"), ("10 in a row", 1, "q", "1 in 1,024")]) + txt(118, 112, "chance at 50% winners")

def e42b():
    return budget(((5, "$400 a trade"), (10, "$200 a trade")))

def e43a():
    return vb([("open", 60, "g", ""), ("mid", 30, "q", ""), ("lunch", 14, "q", ""), ("pm", 26, "q", ""), ("close", 48, "g", "")], k=1, x0=50, gapx=56) + txt(330, 14, "example: one market's day", anchor="end")

def e43b():
    s = txt(20, 30, "10 markets") + txt(20, 84, "2 markets")
    for j in range(10):
        s += rect(120 + j * 22, 22, 16, 8, "q")
    return s + rect(120, 66, 60, 34, "g") + rect(190, 66, 60, 34, "g")

def e44a():
    P = steps([0, 1, -2, -1, -1, -1], y0=50, k=10)
    s = poly(P, "g")
    for x, y in P:
        s += dot(x, y, "g", 3)
    return s + txt(336, 116, "example: rule breaks per week", anchor="end")

def e44b():
    return ledger([("week A · 3 losses", "0 breaks", "t"), ("week B · green", "5 breaks", "r")]) + txt(70, 86, "better work: week A", "lt")

def e45a():
    rnd, s = random.Random(17), line(250, 14, 250, 104, "r", dash=True) + txt(256, 22, "max loss", "lr")
    for j in range(22):
        h = 80 * math.exp(-((j - 8) / 4.5) ** 2)
        x = 30 + j * 13
        s += rect(x, 104, 10, -h, "r" if x >= 250 else "q")
    return s + txt(30, 118, "max drawdown across reshuffles")

def e45b():
    A = steps([1, 1, -1, 1, -1, -1], y0=50, k=12)
    B = steps([-1, -1, -1, 1, 1, 1], y0=50, k=12)
    return poly(A, "g") + poly(B, "r") + txt(336, 116, "same six trades, two orders", anchor="end")

def e46a():
    return ledger([("backtest loss", "$100", "f"), ("live loss", "$150", "r")], ("same trades", "+50% each", "r"))

def e46b():
    A = steps([1.5, -1, 1.5, -1, 1.5, -1, 1.5, -1], y0=70, k=10)
    B = steps([1.5, -1.5, 1.5, -1.5, 1.5, -1.5, 1.5, -1.5], y0=70, k=10)
    return poly(A, "t") + poly(B, "r") + txt(336, A[-1][1] - 6, "backtest", "lt", "end") + txt(336, B[-1][1] + 14, "losses +50%", "lr", "end")

def e47a():
    s = vb([(str(d), 80 * math.exp(-((d - 9) / 4) ** 2), "t", "") for d in range(2, 21, 2)], k=1, x0=26, gapx=31)
    return s + txt(330, 14, "example: days to pass", anchor="end")

def e47b():
    P = [(30 + x * 3, 24 + 80 * (1 - math.exp(-x / 40))) for x in range(0, 101, 5)]
    return poly(P, "g") + txt(30, 16, "pass rate") + txt(330, 118, "size", anchor="end") + txt(330, 40, "example shape", "lg", "end")

def e48a():
    s = rect(30, 40, 300, 16, "q", 3)
    for j in range(10):
        s += rect(30 + j * 12, 40, 10, 16, "r")
    return s + txt(30, 30, "day 1: no buffer yet", "lr") + txt(330, 80, "buffer builds later", anchor="end")

def e48b():
    return vb([("normal order", 30, "q", ""), ("worst first", 62, "r", "")], k=1, x0=90, gapx=130) + txt(330, 14, "example: deepest drawdown", anchor="end")

def e49a():
    s = rect(30, 30, 300, 18, "q", 3) + rect(30, 30, 180, 18, "t", 3) + txt(30, 22, "pass the evaluation")
    s += rect(30, 80, 180, 18, "q", 3) + rect(30, 80, 90, 18, "g", 3) + txt(30, 72, "then reach a first payout")
    return s + txt(30, 116, "two separate numbers")

def e49b():
    return checklist([("profit target", "none"), ("max loss", "same"), ("payout rules", "its own")])


EXTRA = {
    0: ((e0a, "The arithmetic"), (e0b, "What the curve does")),
    1: ((e1a, "Gain needed by drawdown"), (e1b, "Half gone, double needed")),
    2: ((e2a, "The formula"), (e2b, "Stop decides the count")),
    3: ((e3a, "The levels"), (e3b, "Room left")),
    5: ((e5a, "The pause"), (e5b, "Size after a loss")),
    6: ((e6a, "Ten trades"), (e6b, "Expectancy by win rate")),
    7: ((e7a, "Ten losses in a row"), (e7b, "$50,000 after the streak")),
    8: ((e8a, "Point values"), (e8b, "A 10-point move")),
    9: ((e9a, "One day, two floors"), (e9b, "Room at the close")),
    10: ((e10a, "Same R, any size"), (e10b, "Results in R")),
    11: ((e11a, "Risk after the move"), (e11b, "Only one direction")),
    12: ((e12a, "Break-even curve"), (e12b, "40% winners at 1:2")),
    13: ((e13a, "Planned and filled"), (e13b, "Quiet hour and release")),
    14: ((e14a, "Build the size"), (e14b, "Steps of $150")),
    15: ((e15a, "Room after each loss"), (e15b, "Share of the room")),
    16: ((e16a, "Sort by tag"), (e16b, "Three tags")),
    17: ((e17a, "Size grows, price falls"), (e17b, "The final loss")),
    18: ((e18a, "Small targets pay more"), (e18b, "Win rate needed")),
    19: ((e19a, "Add the risk"), (e19b, "Same direction")),
    20: ((e20a, "20-point stop"), (e20b, "40-point stop")),
    21: ((e21a, "When payout unlocks"), (e21b, "Best day sets the bar")),
    22: ((e22a, "MAE of winners"), (e22b, "MFE left behind")),
    23: ((e23a, "Make it shorter"), (e23b, "Calm and stressed")),
    24: ((e24a, "Range of results"), (e24b, "Win rate over time")),
    25: ((e25a, "Before the open"), (e25b, "Stopped or chased")),
    26: ((e26a, "Same dollar risk"), (e26b, "Noise hits the stop")),
    27: ((e27a, "Five accounts"), (e27b, "The day's total")),
    28: ((e28a, "Memory and chart"), (e28b, "One pair per trade")),
    29: ((e29a, "A month of sessions"), (e29b, "Planned and forced")),
    30: ((e30a, "Expected streaks"), (e30b, "Room for ten")),
    31: ((e31a, "A drawdown rule"), (e31b, "Full size and half")),
    32: ((e32a, "Where the result goes"), (e32b, "Small targets suffer")),
    33: ((e33a, "Two speeds"), (e33b, "Risk of rushing")),
    34: ((e34a, "Four numbers"), (e34b, "Once a week")),
    35: ((e35a, "Two grades"), (e35b, "Graded on the plan")),
    36: ((e36a, "Past and unseen"), (e36b, "Tune, lock, judge")),
    37: ((e37a, "Spread at the release"), (e37b, "Two choices")),
    38: ((e38a, "Read these first"), (e38b, "From profit to payout")),
    39: ((e39a, "What you learn"), (e39b, "Then wait")),
    40: ((e40a, "The arithmetic"), (e40b, "Small and often")),
    41: ((e41a, "Before the session"), (e41b, "Prepare, then trade")),
    42: ((e42a, "How likely"), (e42b, "Room per trade")),
    43: ((e43a, "Learn its day"), (e43b, "Wide or deep")),
    44: ((e44a, "The number to lower"), (e44b, "Two weeks")),
    45: ((e45a, "Thousands of orders"), (e45b, "Order matters")),
    46: ((e46a, "Backtest and live"), (e46b, "The curve flattens")),
    47: ((e47a, "Days to pass"), (e47b, "Size and pass rate")),
    48: ((e48a, "No buffer yet"), (e48b, "Order and drawdown")),
    49: ((e49a, "Two numbers"), (e49b, "Funded rules")),
}
