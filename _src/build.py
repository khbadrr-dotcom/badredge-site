#!/usr/bin/env python3
"""Builds the static pages of badredge.com.

Run:  python3 _src/build.py
It writes the HTML files at their published paths. The tools under /tools/<name>/ are
standalone pages and are not touched, except /tools/index.html, which is built here.
"""
import os, re, random, datetime, sys, json
import html
import seo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research
import studies
import tracker
import guide_viz
import lessons
import lesson_art
import tool_art
import videos
from html import escape as esc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://badredge.com"
YEAR = datetime.date.today().year
UPDATED = "December 2026"  # legal pages only. Khaled (Nov 21): NEVER show an "Updated <date>" in the footer or on the homepage.

# The Badr Edge logo: the full moon (badr), drawn in CSS (.moon in assets/site.css).
MARK = '<span class="moon" aria-hidden="true"></span>'
BRAND = f'<a class="brand" href="/" aria-label="Badr Edge home">{MARK}<span class="wm">Badr <span class="word-2">Edge</span></span></a>'

# Payout figure on /about/. Off until the lawyer call clears dollar figures on the site.
SHOW_PAYOUT_FIGURE = False
PAYOUT_FIGURE = "$300,000+"
PAYOUT_PROOF_URL = ""  # link to the payout records page or PDF, once it exists

NAV = [("/tools/indicators/", "Indicators"), ("/research/backtested/", "Backtests"), ("/tools/", "Prop tools"), ("/pine/", '<svg class="nav-lock" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 7V5.2a3 3 0 0 1 6 0V7"/><rect x="3.2" y="7" width="9.6" height="7" rx="1.6"/></svg>Pine Scripts<small class="nav-soon">Invite-only</small>')]

TV_PROFILE = "https://www.tradingview.com/u/kh_badrr/"
BUILD_DATE = datetime.date.today().strftime("%-d %b %Y")

# Free public TradingView indicators: slug, name, one line, TradingView script id ("" until it is published).
INDICATORS = [
    ("session-opening-range", "Session Opening Range", "The opening range of the Asia, London and New York sessions on one chart, and the first candle that closes outside each.", "eGKxMIzJ"),
    ("session-initial-balance", "Session Initial Balance", "The first hour of each session, whether it was narrow or wide against recent sessions, and the first close outside it.", "0dwGwRPH"),
    ("asian-range-breakout", "Asian Range Breakout", "The Asian session high and low, and the first candle that closes outside the range in London and New York hours.", "rrJzoItv"),
    ("key-level-break-retest", "Key Level Break and Retest", "Prior day and Monday highs and lows. After a close through a level it marks the retest that held or the break that failed.", "a5Sjjneb"),
    ("consolidation-box", "Consolidation Box", "Finds tight sideways ranges, draws each as a box and marks how it ends.", "Orubksmf"),
    ("amd-range", "AMD Range 1h and 4h", "The last completed 1-hour or 4-hour candle as a range: the sweep beyond one side and the close back inside.", "KQ6Vsd2P"),
    ("fvg-inversion-zones", "FVG and Inversion Zones", "Fair value gaps and what happens to each: it stays open, or a close through it turns it into an inversion zone.", "K5sXEShP"),
    ("smt-divergence", "SMT Divergence", "Compares the chart with a related market and marks where one made a new swing high or low and the other did not.", "7o4R32Bn"),
    ("pivots-swing-zones", "Pivots and Swing Zones", "Daily pivot levels and recent swing zones on one chart, with the zones that sit next to a pivot highlighted.", "3Af8K60b"),
    ("session-volume-profile", "Prior Session Volume Profile", "The last session's point of control, value area high and value area low, carried into the next session.", "g1nQgdQ5"),
    ("value-area-desk", "Value Area Desk", "Yesterday's value area and POC on today's chart, with how often price returned to the POC on the symbol you are viewing.", "hw1OsgEv"),
    ("noise-area-bands", "Noise Area Bands", "A band around the session open showing how far price normally travels by each time of day.", "dUOtEYwu"),
    ("trend-desk", "Trend Desk", "Four common trend tools in one small table, and the bar where they first agree.", "nIks9loe"),
    ("first-half-hour-bias", "First Half-Hour Bias", "Compares the first and last 30 minutes of the New York session and counts how often they moved the same way.", "SJohkdWf"),
    ("volume-shock", "Volume Shock", "Marks bars with volume far above normal and counts what the next bar did.", "j9YK18Wl"),
    ("gold-hours", "Gold Hours", "Gold's trading hours as time windows, each window's range against a normal hour, and how often price later reached the other side.", "HwCLpqvJ"),
    ("orb-ib-desk", "ORB &amp; IB Desk", "The New York opening range and first hour on one chart, with how often price took the other side later that session.", "JhLAZFM6"),
    ("order-flow-footprint", "Order Flow Footprint", "Volume at each price inside the bar, stacked imbalance zones, and how often price closed back out of a zone after its first retest.", "COwhrfyG"),
    ("htf-candle-map", "HTF Candle Map", "Each trading day drawn as one large candle behind the chart, with how often the side of the open at the halfway point matched the close.", "BIC3aKwf"),
    ("command-center", "Command Center", "Thirty readings from trend, sessions, levels, flow and momentum in one panel, and whether the groups line up on the symbol you are viewing.", "xX5MfLga"),
    ("trend-regime-desk", "Trend Regime Desk", "A trend score from 0 to 10 built from an adaptive line and the higher-timeframe slope, with how long strong readings usually lasted.", "SK7UGpbT"),
    ("flip-scorecard", "Flip Scorecard", "An ATR trailing line that flips with the trend, and a scoreboard of how often each flip reached 2R before the line on your chart.", "UlSIlvaG"),
    ("range-projection-cone", "Range Projection Cone", "How far the day usually stretches from its open by time of day, drawn as 50% and 80% bands from the last 60 days.", "roJPJwBi"),
    ("hull-trend-enhanced", "Hull Trend Enhanced", "A rebuild of the Hull Trend ribbon, teal above and rose below, with an arrow on each confirmed flip and an optional filter.", "73ERO3es"),
    ("gaussian-candles", "Gaussian Candles", "Bell-weighted smoothed candles with a trail line, a 2R test after each flip, and a scoreboard of how those tests ended on your chart.", "enHS31B3"),
    ("smart-money-concepts-signals", "Smart Money Concepts Signals", "Structure, order blocks, fair value gaps and liquidity in one tool, a marker when a sweep, CHoCH and return line up, and a scorecard of how often each one held on your chart.", "Xktb5EcS"),
    ("structure-breaks", "Structure Breaks", "Marks each break of structure and each change of character on confirmed swing points.", ""),
    ("swing-map", "Swing Map", "Labels every confirmed swing as a higher high, higher low, lower high or lower low.", ""),
    ("premium-discount-range", "Premium and Discount Range", "Splits the current swing range into premium, midpoint and discount.", ""),
    ("structure-table", "Structure Table", "A small table showing the swing direction on four timeframes and where they agree.", ""),
    ("liquidity-sweeps", "Liquidity Sweeps", "A wick through a prior swing high or low that closes back inside.", ""),
    ("equal-highs-lows", "Equal Highs and Lows", "Two or more swings at nearly the same price, held as a line until price takes it.", ""),
    ("liquidity-pools", "Liquidity Pools", "Clusters of untouched swing levels drawn as zones and removed once traded through.", ""),
    ("round-number-levels", "Round Number Levels", "Round-number prices near the market and how price behaved at each touch.", "lffdnPNU"),
    ("order-blocks", "Order Blocks", "The last opposite candle before a move that broke structure, kept until price closes through it.", ""),
    ("breaker-blocks", "Breaker Blocks", "Order blocks that failed and now sit on the other side of price.", ""),
    ("wick-rejection-zones", "Wick Rejection Zones", "Long-wick candles at swing extremes, and whether a later retest held.", ""),
    ("supply-demand-zones", "Supply and Demand Zones", "The small base before a strong move away, kept until price closes through it.", ""),
    ("auto-trendlines", "Auto Trendlines", "Lines through confirmed swing points and the first close beyond each one.", ""),
    ("support-resistance-flip", "Support and Resistance Flip", "Swing levels, the close through them, and whether the level held from the other side.", ""),
    ("regression-channel", "Regression Channel", "A straight-line fit with deviation bands that never redraws past bars.", ""),
    ("auto-fibonacci-levels", "Auto Fibonacci Levels", "Retracement levels drawn on the latest confirmed swing, with the level price reacted at.", ""),
    ("session-vwap-bands", "Session VWAP Bands", "VWAP for each session with deviation bands and a count of touches and returns.", ""),
    ("anchored-vwap-set", "Anchored VWAP Set", "VWAP from the day, week and month open on one chart.", ""),
    ("kernel-envelope", "Kernel Regression Bands", "A kernel-smoothed line with bands, calculated on closed bars, and how often a touch of the outer band came back to the line.", "YL3IoseV"),
    ("stretch-from-vwap", "Stretch from VWAP", "How far price sits from VWAP, measured in average ranges, with the session extremes marked.", ""),
    ("squeeze-and-release", "Squeeze and Release", "Shades periods of compressed volatility and marks the bar where it expands.", ""),
    ("rsi-divergence-map", "RSI Divergence Map", "Places where a price swing and an RSI swing disagree, on confirmed swings.", ""),
    ("daily-range-meter", "Daily Range Meter", "How much of the average daily range is used, with projected high and low levels.", ""),
    ("volatility-regime", "Volatility Regime", "Labels the market as quiet, normal or active against its own recent history.", ""),
    ("session-map", "Session Map", "Asia, London and New York as boxes, each with its range against its average.", ""),
    ("opening-gap-levels", "Opening Gap Levels", "New-day and new-week opening gaps as zones, marked filled or open.", ""),
    ("relative-volume-by-time", "Relative Volume by Time", "Each bar's volume against the usual volume for that time of day.", ""),
    ("volume-delta-candles", "Volume Delta Candles", "Estimated buying against selling volume inside each bar, built from lower-timeframe data.", ""),
]

# Published as invite-only on TradingView (source closed). Tagged on the card.
INVITE_ONLY = {"gold-hours", "value-area-desk", "orb-ib-desk", "order-flow-footprint", "htf-candle-map", "trend-regime-desk", "command-center"}
# Khaled 23 Dec: show the invite-only tools on the Indicators and Pine Scripts tabs (replaces the 19 Dec
# "wait for the Paid Space" rule; the Space was declined 22 Dec). Access is by request to a TradingView username.
# Order Flow Footprint is moving to free, so its old invite-only page stays off the site.
ON_SITE_INVITE = ["gold-hours", "value-area-desk", "orb-ib-desk", "trend-regime-desk", "htf-candle-map", "command-center"]
SITE_INDICATORS = [i for i in INDICATORS if i[0] not in INVITE_ONLY or i[0] in ON_SITE_INVITE]
FREE_INDICATORS = [i for i in SITE_INDICATORS if i[0] not in INVITE_ONLY]
INVITE_INDICATORS = sorted((i for i in SITE_INDICATORS if i[0] in INVITE_ONLY), key=lambda i: ON_SITE_INVITE.index(i[0]))
# Free 5-day pass (Khaled 26 Dec: five days, one per trading session): every "request access" button goes to /desk/, which opens the request form.
# The form is a Google Form so each request is counted and nothing depends on a mailbox.
PASS_PAGE = "/desk/"
PASS_FORM = "https://docs.google.com/forms/d/e/1FAIpQLSeKvIOY52AdeuRUXvV_wt8RQVK79MORlWU1RiV3yigKQxIoKg/viewform"
PASS_BTN = f'<a class="btn primary" href="{PASS_PAGE}">Get the free 5-day pass</a>'
PASS_SMALL = "<small>Five trading days of every invite-only tool. No card.</small>"
# Paid plans (prices: Khaled's card 26 Dec 2026, $29 a month or $249 for 12 months, no founding offer).
# The checkout links come from Whop once Khaled has signed up; while they are empty the plans section is not shown.
CHECKOUT_MONTHLY = ""
CHECKOUT_YEARLY = ""


def desk_plans():
    if not (CHECKOUT_MONTHLY and CHECKOUT_YEARLY):
        return ""
    def plan(name, price, per, text, url, ev):
        return (f'<li><b>{name}</b><span><strong class="gold">{price}</strong> {per}. {text}</span>'
                f'<a class="btn primary" href="{url}" target="_blank" rel="noopener" data-ev="{ev}">Choose {name.lower()}</a></li>')
    return f"""
<section id="plans"><div class="wrap">
  <h2 class="inv-steps-h">Keep the tools after <span class="gold">the pass.</span></h2>
  <ol class="inv-steps">
    {plan("Monthly", "$29", "a month", "Every invite-only tool on your TradingView username. Stop any time; access ends with the paid month.", CHECKOUT_MONTHLY, "checkout_monthly")}
    {plan("12 months", "$249", "for 12 months", "The same tools for a full year, paid once.", CHECKOUT_YEARLY, "checkout_yearly")}
  </ol>
  <ul class="pine-points inv-points">
    <li class="reveal"><b>After you pay</b><span>Checkout asks for your TradingView username. Access is added to it within 2 trading days. Open TradingView, Indicators, Invite-only scripts.</span></li>
    <li class="reveal"><b>Refunds</b><span>Full refund within 7 days of the first payment. Ask from your order page at checkout; access is removed on refund.</span></li>
    <li class="reveal"><b>What you get</b><span>Measurement tools for your chart. No trade calls, no signals, no promised results. Not financial advice.</span></li>
  </ul>
  <div class="inv-close"><small>Payments are handled by Whop. We never see your card details. See <a href="/legal/privacy/">Privacy</a>.</small></div>
</div></section>
"""

# Gallery filter: family name -> indicator slugs, in display order.
IND_FAMILIES = [
    ("Sessions and Ranges", ["session-opening-range", "session-initial-balance", "asian-range-breakout", "consolidation-box", "amd-range", "orb-ib-desk", "htf-candle-map"]),
    ("Market Structure", ["structure-breaks", "swing-map", "premium-discount-range", "structure-table"]),
    ("Liquidity", ["liquidity-sweeps", "equal-highs-lows", "liquidity-pools", "round-number-levels"]),
    ("Zones", ["smart-money-concepts-signals", "fvg-inversion-zones", "order-blocks", "breaker-blocks", "wick-rejection-zones", "supply-demand-zones"]),
    ("Levels and Channels", ["key-level-break-retest", "pivots-swing-zones", "auto-trendlines", "support-resistance-flip", "regression-channel", "auto-fibonacci-levels"]),
    ("Fair Value and Bands", ["noise-area-bands", "session-vwap-bands", "anchored-vwap-set", "kernel-envelope", "stretch-from-vwap", "range-projection-cone"]),
    ("Momentum and Volatility", ["smt-divergence", "trend-desk", "squeeze-and-release", "rsi-divergence-map", "daily-range-meter", "volatility-regime", "trend-regime-desk", "flip-scorecard", "hull-trend-enhanced", "gaussian-candles", "command-center"]),
    ("Time and Volume", ["session-volume-profile", "value-area-desk", "first-half-hour-bias", "volume-shock", "gold-hours", "session-map", "opening-gap-levels", "relative-volume-by-time", "volume-delta-candles", "order-flow-footprint"]),
]
IND_FAMILY = {slug: fam for fam, slugs in IND_FAMILIES for slug in slugs}
assert set(IND_FAMILY) == {i[0] for i in INDICATORS}, "every indicator needs exactly one family"

ICONS = {
    "trail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 14l4-4 3 2 4-5 7-3"/><path d="M3 20h5v-3h5v-3h8" stroke-dasharray="2.2 2.6"/></svg>',
    "flag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 21V3.5"/><path d="M5 4h13l-2.5 4L18 12H5"/><path d="M9 4v8M13 4v8" stroke-width="1.2" opacity=".6"/></svg>',
    "ladder": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 20h18"/><path d="M5 20v-4h4v4M10 20v-8h4v8M15 20V8h4v12"/></svg>',
    "breakout": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="10" height="8" rx="1.5" stroke-dasharray="2.2 2.2"/><path d="M6 17v-4M10 16v-3"/><path d="M12 12l8-8M15 4h5v5"/></svg>',
    "ib": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18M3 18h18" stroke-dasharray="2.2 2.6"/><path d="M8 4v16M16 8v10"/><rect x="6" y="8" width="4" height="7" rx="1"/><rect x="14" y="10" width="4" height="5" rx="1"/></svg>',
    "target": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/></svg>',
    "coins": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M3 7v5c0 1.7 2.7 3 6 3s6-1.3 6-3V7"/><path d="M9 15v2c0 1.7 2.7 3 6 3s6-1.3 6-3v-5c0-1.7-2.7-3-6-3"/></svg>',
    "scale": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18M5 21h14M6 7h12M6 7l-3 7a3 3 0 0 0 6 0L6 7zm12 0l-3 7a3 3 0 0 0 6 0l-3-7z"/></svg>',
    "code": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/></svg>',
    "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5z"/><path d="M4 19a2 2 0 0 1 2-2h13"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6l8-3z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>',
}

DISCLAIMER_SHORT = ("Badr Edge publishes educational tools and articles only. Nothing on this site is investment advice, "
                    "a recommendation to buy or sell any instrument, or an offer of any financial service. Simulations are "
                    "hypothetical, rely on the inputs you provide and do not predict future results. Trading futures and "
                    "leveraged products involves substantial risk of loss and is not suitable for everyone.")


THEME_INIT = ("<script>(function(){var t;try{t=localStorage.getItem('be-theme')}catch(e){}"
              "if(t!=='light'&&t!=='dark')t=window.matchMedia&&matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';"
              "document.documentElement.setAttribute('data-theme',t);document.documentElement.classList.add('js')})();</script>")

THEME_BTN = ('<button class="theme-btn" type="button" aria-label="Switch theme" title="Switch theme">'
             '<svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'
             '<svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></svg></button>')



OG_VERSION = "2"


def og_cards():
    """One share card per page: path -> (white part, gold part, eyebrow, footer). Rendered by _src/og/render.js."""
    free, edu = "FREE · NO SIGN-UP", "EDUCATIONAL · NOT ADVICE"
    cards = {
        "/tools/pass/": ("Prop Pass", "Simulator", "Free tool · pass odds", free),
        "/tools/payout/": ("Payout", "Simulator", "Free tool · payout timing", free),
        "/tools/sizing/": ("Contract", "Sizing", "Free tool · size against the max loss", free),
        "/tools/indicators/": ("TradingView", "indicators.", "Open source and invite-only", "TRADINGVIEW"),
        "/guides/": ("Guides for", "prop traders.", "Free guides", free),
        "/guides/trailing-drawdown/": ("Trailing", "drawdown", "Guide · 8 min read", free),
        "/guides/prop-evaluation-math/": ("Evaluation", "math", "Guide · 9 min read", free),
        "/guides/contract-sizing/": ("Sizing against", "the max loss", "Guide · 8 min read", free),
        "/guides/opening-range-breakout/": ("Opening range", "breakout", "Guide · 6 min read", free),
        "/guides/initial-balance/": ("Initial", "Balance", "Guide · 6 min read", free),
        "/research/method/": ("Two tracks,", "one gate.", "Research method", edu),
        "/research/backtested/": ("Strategy", "Lab.", "Exploratory · in forward testing", edu),
        "/research/under-observation/": ("Noise-area momentum", "on MNQ", "In forward testing", edu),
        "/research/profitable-backtests/": ("Do profitable", "backtests survive?", "Working paper · 325 variants", "RESEARCH · NOT ADVICE"),
        "/research/wider-search/": ("What survives", "a wider search?", "Working paper · 48M settings", "RESEARCH · NOT ADVICE"),
        "/pine/": ("Invite-only", "Pine Scripts", "Access on request", "TRADINGVIEW"),
        "/desk/": ("Free", "5-day pass", "Every invite-only tool", "TRADINGVIEW"),
        "/about/": ("Who is behind", "Badr Edge", "The desk behind the tools", free),
        "/about/videos/": ("How these videos", "are made", "One question, one count", edu),
    }
    for f in research.FAMILIES:
        name = re.sub(r"\s*\(.*?\)", "", f["name"])
        if ":" in name:
            h, g = name.split(":", 1); h += ":"; g = g.strip()
        else:
            h, _, g = name.rpartition(" ")
        cards[research.family_url(f["slug"])] = (h, g, "Research family", edu)
        if research.has_results(f["slug"]):
            cards[f"/research/backtested/{f['slug']}/"] = (h, g, "Backtests · exploratory", edu)
    return cards


def og_slug(path):
    return path.strip("/").replace("/", "-")


def og_image(path):
    """Share card per page, falling back to the section card; the version query makes chat apps fetch the new image."""
    if path in og_cards():
        return f"{SITE}/assets/og/{og_slug(path)}.jpg?v={OG_VERSION}"
    name = "tools" if path.startswith("/tools") else "research" if path.startswith("/research") else "home"
    return f"{SITE}/assets/og-{name}.jpg?v={OG_VERSION}"


def og_tags(title, desc, path):
    img = og_image(path)
    t = "Badr Edge · Day trader toolkit" if path == "/" else title
    return f"""<meta property="og:title" content="{t}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Badr Edge: a gold moon with orbiting tickers and candles">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{img}">"""

def head(title, desc, path, extra=""):
    full = title if title == "Badr Edge" else f"{title} · Badr Edge"
    return f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{THEME_INIT}
<title>{full}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#07080a">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Badr Edge">
<meta property="og:url" content="{SITE}{path}">
{og_tags(full, desc, path)}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400..800&family=Geist+Mono:wght@400..600&display=swap">
<link rel="stylesheet" href="/assets/site.css">
<script src="/assets/theme.js" defer></script>
{seo.jsonld(path, html.unescape(title), html.unescape(desc), og_image(path))}
{extra}</head>
<body>
<div class="sky" aria-hidden="true"><i class="sky-stars"></i><i class="sky-stars s2"></i><i class="sky-aurora a1"></i><i class="sky-aurora a2"></i><i class="sky-aurora a3"></i><svg class="sky-orbits" viewBox="0 0 1200 1200" preserveAspectRatio="xMidYMid slice"><g><ellipse cx="600" cy="600" rx="560" ry="170" transform="rotate(-14 600 600)"/><ellipse cx="600" cy="600" rx="430" ry="128" transform="rotate(20 600 600)"/><ellipse cx="600" cy="600" rx="720" ry="230" transform="rotate(4 600 600)"/></g></svg><svg class="sky-chart" viewBox="0 0 800 800"><g><circle cx="400" cy="400" r="380" class="c1"/><circle cx="400" cy="400" r="372" class="tk"/><circle cx="400" cy="400" r="300" class="c2"/><circle cx="400" cy="400" r="210" class="c2"/><line x1="400" y1="10" x2="400" y2="790"/><line x1="10" y1="400" x2="790" y2="400"/></g></svg></div>
"""

def header(active):
    # Menu: Indicators, Backtests, Prop tools, Pine Scripts. No highlighted button; a gold line shows under a tab on hover.
    links = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == active else ""}>{label}</a>' for href, label in NAV)
    return f"""<header class="site-head">
  <div class="wrap">
    {BRAND}
    <nav class="nav" id="nav" aria-label="Main">{links}</nav>
    <div class="head-actions">{THEME_BTN}<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button></div>
  </div>
</header>
<main>
"""


def footer():
    return f"""</main>
<footer class="site-foot">
  <div class="wrap">
    <div class="ft-sign"><div class="ft-id">{BRAND}<a class="ft-mail" href="mailto:hello@badredge.com">hello@badredge.com</a></div>
    <div class="foot-social ft-icons">
          <a href="https://www.youtube.com/@badredge" target="_blank" rel="noopener" aria-label="Badr Edge on YouTube" title="YouTube"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg></a>
          <a href="https://www.instagram.com/badr_edge/" target="_blank" rel="noopener" aria-label="Badr Edge on Instagram" title="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077"/></svg></a>
          <a href="https://www.tiktok.com/@badr_edge" target="_blank" rel="noopener" aria-label="Badr Edge on TikTok" title="TikTok"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg></a>
          <a href="https://x.com/Badredge" target="_blank" rel="noopener" aria-label="Badr Edge on X" title="X"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/></svg></a>
          <a href="https://www.threads.com/@badr_edge" target="_blank" rel="noopener" aria-label="Badr Edge on Threads" title="Threads"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.186 24h-.007c-3.581-.024-6.334-1.205-8.184-3.509C2.35 18.44 1.5 15.586 1.472 12.01v-.017c.03-3.579.879-6.43 2.525-8.482C5.845 1.205 8.6.024 12.18 0h.014c2.746.02 5.043.725 6.826 2.098 1.677 1.29 2.858 3.13 3.509 5.467l-2.04.569c-1.104-3.96-3.898-5.984-8.304-6.015-2.91.022-5.11.936-6.54 2.717C4.307 6.504 3.616 8.914 3.589 12c.027 3.086.718 5.496 2.057 7.164 1.43 1.783 3.631 2.698 6.54 2.717 2.623-.02 4.358-.631 5.8-2.045 1.647-1.613 1.618-3.593 1.09-4.798-.31-.71-.873-1.3-1.634-1.75-.192 1.352-.622 2.446-1.284 3.272-.886 1.102-2.14 1.704-3.73 1.79-1.202.065-2.361-.218-3.259-.801-1.063-.689-1.685-1.74-1.752-2.964-.065-1.19.408-2.285 1.33-3.082.88-.76 2.119-1.207 3.583-1.291a13.853 13.853 0 0 1 3.02.142c-.126-.742-.375-1.332-.75-1.757-.513-.586-1.308-.883-2.359-.89h-.029c-.844 0-1.992.232-2.721 1.32L7.734 7.847c.98-1.454 2.568-2.256 4.478-2.256h.044c3.194.02 5.097 1.975 5.287 5.388.108.046.216.094.321.142 1.49.7 2.58 1.761 3.154 3.07.797 1.82.871 4.79-1.548 7.158-1.85 1.81-4.094 2.628-7.277 2.65Zm1.003-11.69c-.242 0-.487.007-.739.021-1.836.103-2.98.946-2.916 2.143.067 1.256 1.452 1.839 2.784 1.767 1.224-.065 2.818-.543 3.086-3.71a10.5 10.5 0 0 0-2.215-.221z"/></svg></a>
          <a href="https://www.tradingview.com/u/kh_badrr/" target="_blank" rel="noopener" aria-label="Badr Edge on TradingView" title="TradingView"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15.8654 8.2789c0 1.3541-1.0978 2.4519-2.452 2.4519-1.354 0-2.4519-1.0978-2.4519-2.452 0-1.354 1.0978-2.4518 2.452-2.4518 1.3541 0 2.4519 1.0977 2.4519 2.4519zM9.75 6H0v4.9038h4.8462v7.2692H9.75Zm8.5962 0H24l-5.1058 12.173h-5.6538z"/></svg></a>
        </div>
    </div>
    <nav class="ft-index" aria-label="Footer">
      <details class="ft-col" open><summary><a href="/tools/indicators/">Indicators</a></summary><ul>
        <li><a href="/tools/indicators/">All indicators</a></li>
        <li><a href="/tools/clock/">Session clock</a></li>
        <li><a href="{TV_PROFILE}" target="_blank" rel="noopener">TradingView profile</a></li>
        <li><a href="/pine/">Pine Scripts <span class="ft-soon">Invite-only</span></a></li>
        <li><a href="/desk/">Free 5-day pass</a></li>
      </ul></details>
      <details class="ft-col" open><summary><a href="/research/backtested/">Backtests</a></summary><ul>
        <li><a href="/research/backtested/">Results after costs</a></li>
        <li><a href="/research/">Research</a></li>
        <li><a href="/research/method/">Method</a></li>
        <li><a href="/research/profitable-backtests/">Study: 325 variants</a></li>
        <li><a href="/research/wider-search/">Study: 48M settings</a></li>
      </ul></details>
      <details class="ft-col" open><summary><a href="/tools/">Prop tools</a></summary><ul>
        <li><a href="/tools/pass/">Prop Pass Simulator</a></li>
        <li><a href="/tools/payout/">Payout Simulator</a></li>
        <li><a href="/tools/sizing/">Contract Sizing</a></li>
      </ul></details>
      <details class="ft-col" open><summary><a href="/guides/">Guides</a></summary><ul>
        <li><a href="/guides/trailing-drawdown/">Trailing drawdown</a></li>
        <li><a href="/guides/prop-evaluation-math/">Evaluation math</a></li>
        <li><a href="/guides/contract-sizing/">Contract sizing</a></li>
        <li><a href="/guides/opening-range-breakout/">Opening range breakout</a></li>
        <li><a href="/guides/initial-balance/">Initial balance</a></li>
      </ul></details>
    </nav>
    <div class="ft-legal">
      <p><strong>Educational only.</strong> {DISCLAIMER_SHORT}</p>
      <p>Prop firm names are used only to describe rule styles. Badr Edge is not affiliated with or endorsed by any firm, broker or exchange.</p>
    </div>
    <div class="ft-bar">
      <span class="ft-copy">&copy; {YEAR} Badr Edge</span>
      <span class="ft-links"><a href="/about/">Who is behind Badr Edge</a><a href="/faq/">FAQ</a><a href="/legal/disclaimer/">Disclaimer</a><a href="/legal/privacy/">Privacy</a></span>
    </div>
  </div>
</footer>
<button type="button" class="to-top" aria-label="Back to top" title="Back to top"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5.5 11.5 12 5l6.5 6.5"/></svg></button>
<script>
(() => {{
  const t = document.querySelector('.to-top');
  if (t) {{
    const f = () => t.classList.toggle('show', scrollY > 400);
    addEventListener('scroll', f, {{ passive: true }}); f();
    t.addEventListener('click', () => scrollTo({{ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }}));
  }}
  const b = document.querySelector('.menu-btn'), n = document.getElementById('nav');
  if (b) b.addEventListener('click', () => {{ const o = n.classList.toggle('open'); b.setAttribute('aria-expanded', o); b.textContent = o ? 'Close' : 'Menu'; }});
  if (matchMedia('(max-width: 760px)').matches) document.querySelectorAll('.ft-col').forEach(d => d.removeAttribute('open'));
  document.querySelectorAll('.ft-col summary').forEach(sm => sm.addEventListener('click', e => {{
    const phone = matchMedia('(max-width: 760px)').matches;
    if (!phone) {{ if (!e.target.closest('a')) e.preventDefault(); }}
    else if (e.target.closest('a')) {{ e.preventDefault(); sm.parentElement.open = !sm.parentElement.open; }}
  }}));
  const els = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {{
    const io = new IntersectionObserver(es => es.forEach(e => {{ if (e.isIntersecting) {{ e.target.classList.add('in'); io.unobserve(e.target); }} }}), {{ rootMargin: '0px 0px -8% 0px' }});
    els.forEach(el => io.observe(el));
  }} else els.forEach(el => el.classList.add('in'));
}})();
</script>
</body>
</html>
"""


def page(path, title, desc, active, body, extra=""):
    out = os.path.join(ROOT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path.strip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if "vid-btn" in body:
        extra += videos.SCRIPT   # click-to-play videos (guides, indicator cards)
    with open(out, "w", encoding="utf-8") as f:
        f.write(head(title, desc, path, extra) + header(active) + body + footer())
    return path


# ───────────────────────── Hero illustration ─────────────────────────
def hero_svg():
    """An illustrative account path with a trailing end-of-day floor that locks at the start balance."""
    rnd = random.Random(11)
    start, mll, days = 0.0, 2000.0, 34
    bal, peak, floor = start, start, start - mll
    pts_b, pts_f = [(0, bal)], [(0, floor)]
    moves = [180, -120, 260, 90, -210, 310, -90, 150, 240, -330, 120, 200, -60, 280, -150, 90, 330, -240,
             160, 210, -110, 70, 260, -190, 140, 220, -80, 300, -270, 120, 190, 80, -130, 240]
    for d in range(1, days + 1):
        bal += moves[d - 1]
        peak = max(peak, bal)
        floor = min(peak - mll, start)
        pts_b.append((d, bal))
        pts_f.append((d, floor))
    W, H, L, R, T, B = 520, 280, 46, 12, 14, 26
    lo, hi = -2300, max(b for _, b in pts_b) + 400
    x = lambda d: L + d / days * (W - L - R)
    y = lambda v: T + (hi - v) / (hi - lo) * (H - T - B)
    path = lambda pts: " ".join(("M" if i == 0 else "L") + f"{x(d):.1f},{y(v):.1f}" for i, (d, v) in enumerate(pts))
    area = path(pts_b) + f" L{x(days):.1f},{y(lo):.1f} L{x(0):.1f},{y(lo):.1f} Z"
    grid = ""
    for v, lab in [(0, "start"), (-2000, "−$2,000"), (2000, "+$2,000"), (4000, "+$4,000")]:
        if lo <= v <= hi:
            grid += f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="rgba(255,255,255,.08)" stroke-dasharray="{"0" if v == 0 else "3 4"}"/>'
            grid += f'<text x="{L-6}" y="{y(v)+4:.1f}" text-anchor="end" fill="#5e636c" font-size="10" font-family="JetBrains Mono,ui-monospace,Menlo,monospace">{lab}</text>'
    return f"""<svg viewBox="0 0 {W} {H}" role="img" aria-label="Illustration: an account balance rising while its trailing loss floor follows it up and then locks at the starting balance">
  <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9b46c" stop-opacity=".28"/><stop offset="1" stop-color="#d9b46c" stop-opacity="0"/></linearGradient></defs>
  {grid}
  <path d="{area}" fill="url(#g)"/>
  <path d="{path(pts_f)}" fill="none" stroke="#e07a6c" stroke-width="2" stroke-linejoin="round"/>
  <path d="{path(pts_b)}" fill="none" stroke="#d9b46c" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>
</svg>"""


# ───────────────────────── Hero chart ─────────────────────────
def desk_chart():
    """Illustrative 5-minute session: an opening range, a false break lower, the breakout and a retest.
    Deterministic, drawn with CSS classes so it follows the light/dark theme."""
    rnd = random.Random(7)
    # target closes for each bar: range, sweep below, breakout, retest of range high, continuation
    path = ([101.6, 102.8, 101.2, 103.4, 102.1, 103.0] + [101.0, 99.9, 100.6, 102.4, 103.6, 104.9, 106.2, 105.4,
            107.1, 108.3, 107.0, 105.6, 104.7, 105.3, 106.6, 108.0, 109.2, 108.6, 110.1, 111.4, 110.7, 112.0,
            112.9, 112.2, 113.6, 114.1, 113.2, 114.6])
    bars, prev = [], 102.2
    for c in path:
        c += rnd.uniform(-.25, .25)
        o = prev + rnd.uniform(-.3, .3)
        hi = max(o, c) + rnd.uniform(.2, .9)
        lo = min(o, c) - rnd.uniform(.2, .9)
        bars.append((o, hi, lo, c)); prev = c
    n = len(bars)
    W, H, L, R, T, B = 560, 236, 4, 58, 10, 18
    lo_p, hi_p = 98.0, 116.0
    bw = (W - L - R) / n
    x = lambda i: L + (i + .5) * bw
    y = lambda v: T + (hi_p - v) / (hi_p - lo_p) * (H - T - B)
    out = []
    last = bars[-1][3]
    for v in range(98, 117, 3):
        if abs(y(v) - y(last)) < 13: 
            out.append(f'<line class="ch-grid" x1="{L}" x2="{W-R+6}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>'); continue
        out.append(f'<line class="ch-grid" x1="{L}" x2="{W-R+6}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>'
                   f'<text class="ch-axis" x="{W-R+12}" y="{y(v)+3:.1f}">{2380+v*1.0:.1f}</text>')
    for i in range(0, n, 6):
        out.append(f'<line class="ch-grid" x1="{x(i):.1f}" x2="{x(i):.1f}" y1="{T}" y2="{H-B}"/>')
    t0 = 9 * 60 + 30
    for i in range(0, n, 6):
        m = t0 + i * 5
        out.append(f'<text class="ch-axis" x="{x(i):.1f}" y="{H-4}" text-anchor="middle">{m//60:02d}:{m%60:02d}</text>')
    orh = max(b[1] for b in bars[:6]); orl = min(b[2] for b in bars[:6])
    out.append(f'<rect class="ch-or" x="{L}" y="{y(orh):.1f}" width="{x(5)+bw/2-L:.1f}" height="{y(orl)-y(orh):.1f}"/>')
    for v, lab in [(orh, "OR HIGH"), (orl, "OR LOW")]:
        out.append(f'<line class="ch-orl" x1="{L}" x2="{W-R+6}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>'
                   f'<text class="ch-orlab" x="{W-R-2}" text-anchor="end" y="{y(v)-5 if lab == "OR HIGH" else y(v)+12:.1f}">{lab}</text>')
    # session average line
    acc, vw = 0, []
    for i, (o, h, l, c) in enumerate(bars):
        acc += (h + l + c) / 3; vw.append((i, acc / (i + 1)))
    out.append('<path class="ch-vw" d="' + " ".join(("M" if i == 0 else "L") + f"{x(i):.1f},{y(v):.1f}" for i, v in vw) + '"/>')
    for i, (o, h, l, c) in enumerate(bars):
        up = c >= o
        k = "up" if up else "dn"
        top, bot = y(max(o, c)), y(min(o, c))
        out.append(f'<line class="ch-wick-{k}" x1="{x(i):.1f}" x2="{x(i):.1f}" y1="{y(h):.1f}" y2="{y(l):.1f}"/>'
                   f'<rect class="ch-{k}" x="{x(i)-bw*.32:.1f}" y="{top:.1f}" width="{bw*.64:.1f}" height="{max(bot-top, 1):.1f}"/>')
    last = bars[-1][3]
    out.append(f'<line class="ch-lastl" x1="{x(n-1):.1f}" x2="{W-R+6}" y1="{y(last):.1f}" y2="{y(last):.1f}"/>'
               f'<rect class="ch-last" x="{W-R+6}" y="{y(last)-8:.1f}" width="{R-4}" height="16" rx="2"/>'
               f'<text class="ch-lastt" x="{W-R+12}" y="{y(last)+3.5:.1f}">{2380+last:.1f}</text>')
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Illustration: a five-minute futures chart with an opening range, '
            f'a false break below it, a breakout above and a retest">' + "".join(out) + "</svg>")


# ───────────────────────── Pages ─────────────────────────
TOOLS = [
    ("/tools/pass/", "target", "Prop Pass Simulator",
     "Thousands of simulated evaluation attempts with your numbers and a firm's rules: trailing max loss, daily limit, best-day consistency and minimum days.",
     ["Pass and fail odds by contract size", "Median days to pass", "Why attempts fail", "TradingView CSV import"]),
    ("/tools/payout/", "coins", "Payout Simulator",
     "Models the funded account after you pass: winning-day rules, buffers, splits and caps, so you know how long a first payout takes.",
     ["Odds of reaching a first payout", "Days to payout and to the cap", "Compare firm-style rule sets", "Portfolio of strategies"]),
    ("/tools/sizing/", "scale", "Contract Sizing",
     "Finds the contract size that keeps a trailing max loss safe, scales it as your buffer grows, and stress-tests the ladder eight ways.",
     ["Size for today's buffer", "Short-term forecast fan", "Stress and out-of-sample tests", "CSV and Excel import"]),
]

GUIDES = [
    ("/guides/trailing-drawdown/", "Trailing drawdown, explained with numbers",
     "End-of-day, intraday and static drawdown, when the floor locks, and the mistakes that end accounts.", "8 min read"),
    ("/guides/prop-evaluation-math/", "The math of passing a prop evaluation",
     "Why the target-to-max-loss ratio, your loss per trade and your give-up date decide the outcome more than win rate.", "9 min read"),
    ("/guides/contract-sizing/", "Sizing contracts against a trailing max loss",
     "Micros vs minis, dollars per point, and a simple buffer ladder that grows size only when the account can afford it.", "8 min read"),
    ("/guides/opening-range-breakout/", "Opening range breakout (ORB), for beginners",
     "What the opening range is, what counts as a breakout, where the risk sits and why many breakouts fail.", "6 min read"),
    ("/guides/initial-balance/", "The initial balance (IB), for beginners",
     "The first hour's high and low, range extensions, and how traders use the IB as a map for the rest of the day.", "6 min read"),
]


def tool_cards():
    out = []
    for href, icon, name, desc, bullets in TOOLS:
        lis = "".join(f"<li>{b}</li>" for b in bullets)
        out.append(f"""<a class="card reveal" href="{href}">
        <span class="tagline">Free</span>
        <h3>{name}</h3>
        <p>{desc}</p>
        {tool_art.BY_HREF[href]()}
        <ul>{lis}</ul>
        <span class="go">Open tool &rarr;</span>
      </a>""")
    return "\n      ".join(out)


GUIDE_ICONS = {"/guides/trailing-drawdown/": "trail", "/guides/prop-evaluation-math/": "flag", "/guides/contract-sizing/": "ladder",
               "/guides/opening-range-breakout/": "breakout", "/guides/initial-balance/": "ib"}


def guide_cards():
    return "\n      ".join(f"""<a class="card reveal" href="{h}">
        <div class="icon">{ICONS[GUIDE_ICONS.get(h, 'book')]}</div>
        <h3>{t}</h3>
        <p>{d}</p>
        <span class="go">{m} &rarr;</span>
      </a>""" for h, t, d, m in GUIDES)


SESSIONS = [  # key, name, IANA zone, open, close (local exchange time, Mon-Fri). Forex week: Sun 17:00 to Fri 17:00 New York.
    ("sydney", "Sydney", "Australia/Sydney", "07:00", "16:00"),
    ("tokyo", "Tokyo", "Asia/Tokyo", "09:00", "18:00"),
    ("london", "London", "Europe/London", "08:00", "17:00"),
    ("ny", "New York", "America/New_York", "08:00", "17:00"),
]

# Quick risk tab on the homepage board: symbol, dollars per point, tick label, tick size, default stop in points (CME specs).
# Typical move row under the sessions: key in typical_move.json, chip label, subtitle.
MOVE_MARKETS = [
    ("GC", "GC", "Gold · GC, MGC"),
    ("ES", "ES", "S&P · ES, MES"),
    ("NQ", "NQ", "Nasdaq · NQ, MNQ"),
    ("YM", "YM", "Dow · YM, MYM"),
]

RISK_MARKETS = [
    ("GC", 100, "0.10", 0.1, 6.5),
    ("MGC", 10, "0.10", 0.1, 6.5),
    ("MES", 5, "0.25", 0.25, 8),
    ("MNQ", 2, "0.25", 0.25, 30),
    ("MYM", 0.5, "1", 1, 60),
]


HOL_LABEL = {"early": "Early close", "closed": "Closed", "short": "Half day", "bank": "Bank holiday", "uk": "UK holiday"}


def holiday_row(day, name, kind, tag, halts, reopen, note):
    """A market or bank holiday in the High impact list. Halt and reopen times are Chicago (CME) time; the page shows them in the visitor's time."""
    from zoneinfo import ZoneInfo
    ct, utc = ZoneInfo("America/Chicago"), datetime.timezone.utc
    d = datetime.date.fromisoformat(day)
    iso = lambda hm: datetime.datetime.combine(d, datetime.time(*map(int, hm.split(":"))), ct).astimezone(utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lt = lambda hm: f'<i data-t="{iso(hm)}"></i>'
    end = datetime.datetime.combine(d + datetime.timedelta(days=1), datetime.time(0), ct).astimezone(utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    label = HOL_LABEL[kind]
    if halts:
        start = iso(halts[0][1])
        if len(halts) > 1 and len({h for _, h in halts}) == 1:
            halts = [(" and ".join(l if i == 0 else l.lower() for i, (l, _) in enumerate(halts)), halts[0][1])]
        bits = [f'{l} {"halt " if kind == "early" and i == 0 else ""}{lt(h)}' for i, (l, h) in enumerate(halts)]
        if reopen:
            bits.append(f'Reopens {lt(reopen)}')
        when = '<small class="ev-time"></small>'
    else:
        start = f"{day}T12:00:00Z"
        bits = []
        when = f'<small class="ev-time" data-fixed>{"All day" if kind != "closed" else "Closed"}</small>'
    if note:
        bits.append(esc(note))
    html = (f'<div class="ev-row ev-hol k-{kind}" data-t="{start}" data-end="{end}" hidden><span class="ev-when"><b class="ev-day"></b>{when}</span>'
            f'<span class="ev-name"><b>{esc(name)} <em class="ev-tag">{label}</em></b><small>{" · ".join(bits)}</small></span>'
            f'<span class="ev-src">{tag}</span>'
            f'<span class="ev-imp ev-hol-ic" aria-label="Market holiday"><svg viewBox="0 0 14 14" aria-hidden="true"><rect x="1.5" y="2.5" width="11" height="10" rx="2"/><path d="M1.5 6h11M4.5 1v3M9.5 1v3"/></svg></span></div>')
    return start, 1, html


def market_board():
    import json
    cal = json.load(open(os.path.join(os.path.dirname(__file__), "calendar.json")))
    ses = "".join(
        f'<div class="fx-row" data-k="{k}" data-tz="{tz}" data-o="{o}" data-c="{c}">'
        f'<div class="fx-id"><b>{n}</b><span class="fx-clock">--:--</span><span class="fx-st"><i></i><em>&nbsp;</em></span></div>'
        f'<div class="fx-track"></div></div>'
        for k, n, tz, o, c in SESSIONS)
    ticks = "".join(f'<span style="left:{h / 24 * 100:.4f}%"{" class=minor" if h % 6 else ""}>{h:02d}</span>' for h in range(0, 25, 3))
    rows = [(t, 0,
        f'<div class="ev-row" data-t="{t}" hidden><span class="ev-when"><b class="ev-day"></b><small class="ev-time"></small></span>'
        f'<span class="ev-name"><b>{title}</b><small>USD · {per}</small></span>'
        f'<span class="ev-src">{src}</span>'
        f'<span class="ev-imp" aria-label="High impact"><i></i><i></i><i></i></span></div>')
        for t, title, per, src in cal["events"]]
    rows += [holiday_row(*h) for h in cal.get("holidays", [])]
    ev = "".join(r for _, _, r in sorted(rows, key=lambda r: (r[0], r[1])))
    mv = json.load(open(os.path.join(os.path.dirname(__file__), "data", "typical_move.json")))
    mv_js = json.dumps([[k, n, sub, mv["markets"][k]] for k, n, sub in MOVE_MARKETS])
    mv_chips = "".join(f'<button type="button" data-i="{i}" aria-pressed="{str(i == 0).lower()}">{n}</button>' for i, (k, n, sub) in enumerate(MOVE_MARKETS))
    rk_js = json.dumps([[m[0], m[1], m[2], m[3], m[4]] for m in RISK_MARKETS])
    RISK_PT = [('$' + (f'{m[1]:.2f}' if m[1] < 1 else f'{m[1]:g}')) for m in RISK_MARKETS]
    rk_chips = "".join(f'<button type="button" data-i="{i}" aria-pressed="{str(i == 1).lower()}"><b>{m[0]}</b><small>{RISK_PT[i]} / pt</small></button>' for i, m in enumerate(RISK_MARKETS))
    return f'''    <div class="term board reveal">
      <div class="term-bar"><div class="mb-tabs" role="tablist"><button role="tab" aria-selected="true" data-tab="mk">Sessions</button><button role="tab" aria-selected="false" data-tab="ev">High impact</button><button role="tab" aria-selected="false" data-tab="rk">Risk</button></div><span class="term-tag ss-tz">Your time</span></div>
      <div class="mb-pane" data-pane="mk"><div class="fx-head"><div class="fx-now-time"><b class="fx-clock-main">--:--</b><span class="fx-date">&nbsp;</span></div><div class="fx-status"><i></i><span>&nbsp;</span></div></div><div class="fx-body"><div class="fx-axis"><span class="fx-axis-l">Sessions</span><div class="fx-ticks">{ticks}</div></div>{ses}<div class="fx-row mv-row"><div class="fx-id"><b>Typical move</b><span class="fx-clock mv-sub">Gold · GC, MGC</span></div><div class="mv-bars" role="list" aria-label="Median range for each hour of the day"></div></div><div class="fx-plot" aria-hidden="true"><i class="fx-now"><em>--:--</em></i></div></div><div class="mv-foot"><div class="mv-mk" role="group" aria-label="Market">{mv_chips}</div><dl class="mv-read"><div><dt class="mv-lab">This hour</dt><dd class="num"><b class="mv-now">--</b><small class="mv-x"></small></dd></div><div><dt>Peak hour</dt><dd class="num"><b class="mv-hi">--</b><small class="mv-hiv"></small></dd></div></dl></div><p class="ev-src-note">Forex session hours in your time zone, detected from your browser. The market trades Sunday 17:00 to Friday 17:00 New York. Holidays are not shown. Typical move: median high-to-low of each one-hour bar, last 12 months, front-month GC, ES, NQ and YM (micros move the same points). Dashed line is the day median. Past data, not a forecast.</p></div>
      <div class="mb-pane" data-pane="ev" hidden><div class="ev-next"><span class="dot"></span><span class="ev-next-txt">Next release</span></div>{ev}<p class="ev-src-note">US high-impact releases from the official BLS, BEA, Census and Fed schedules, plus US and UK holidays with CME hours for index and gold futures. Shown in your time. Check holiday hours with your prop firm.</p></div>
      <div class="mb-pane rk" data-pane="rk" hidden><div class="rk-mk" role="group" aria-label="Market">{rk_chips}</div><div class="rk-in"><label class="rk-f"><span>Risk per trade</span><em>$</em><input id="rk-risk" type="number" inputmode="decimal" min="0" step="10" value="250"></label><label class="rk-f"><span>Stop distance</span><input id="rk-stop" type="number" inputmode="decimal" min="0" step="0.1" value="6.5"><em>pts</em></label></div><div class="rk-res"><div class="rk-big"><span>Contracts</span><b class="num" id="rk-n">3</b></div><dl class="rk-stats"><div><dt>Risk used</dt><dd class="num"><b id="rk-real">$195</b><small id="rk-pc">78%</small></dd></div><div><dt>Per contract</dt><dd class="num"><b id="rk-per">$65</b><small id="rk-calc">6.5 × $10</small></dd></div><div><dt>One tick</dt><dd class="num"><b id="rk-tick">$1</b><small id="rk-tsz">0.10 pts</small></dd></div></dl></div><div class="rk-sens"><div class="rk-sens-h"><span>Same risk, other stops</span><span class="rk-msg" id="rk-msg"></span></div><table class="rk-tbl num"><tbody><tr><th scope="row">Stop, pts</th></tr><tr><th scope="row">Contracts</th></tr></tbody></table></div><p class="ev-src-note">Contract values from CME specifications. Contracts round down. Commissions and slippage are not included. Educational tool, not a recommendation.</p></div>
    </div>
    <script>(function(){{var b=document.querySelector('.board');if(!b)return;
b.querySelectorAll('[data-tab]').forEach(function(t){{t.onclick=function(){{b.querySelectorAll('[data-tab]').forEach(function(x){{x.setAttribute('aria-selected',x===t)}});b.querySelectorAll('[data-pane]').forEach(function(p){{p.hidden=p.dataset.pane!==t.dataset.tab}})}}}});
function off(tz,d){{var p={{}};new Intl.DateTimeFormat('en-US',{{timeZone:tz,hourCycle:'h23',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'}}).formatToParts(d).forEach(function(x){{p[x.type]=+x.value}});return Date.UTC(p.year,p.month-1,p.day,p.hour%24,p.minute,p.second)-Math.floor(d/1000)*1000}}
function zt(tz,y,m,d,hm){{var g=Date.UTC(y,m,d,+hm.slice(0,2),+hm.slice(3));return g-off(tz,new Date(g-off(tz,new Date(g))))}}
function ymd(tz,d){{var p={{}};new Intl.DateTimeFormat('en-US',{{timeZone:tz,year:'numeric',month:'2-digit',day:'2-digit',weekday:'short'}}).formatToParts(d).forEach(function(x){{p[x.type]=x.value}});return [+p.year,+p.month-1,+p.day,p.weekday]}}
function spans(r,from){{var tz=r.dataset.tz,out=[];for(var i=-2;i<9;i++){{var t=ymd(tz,new Date(from+i*864e5));if(t[3]==='Sat'||t[3]==='Sun')continue;var x=[zt(tz,t[0],t[1],t[2],r.dataset.o),zt(tz,t[0],t[1],t[2],r.dataset.c)];if(!out.some(function(y){{return y[0]===x[0]}}))out.push(x)}}return out.sort(function(a,b){{return a[0]-b[0]}})}}
function wk(t){{var d=ymd('America/New_York',new Date(t)),w=d[3],h=+new Intl.DateTimeFormat('en-US',{{timeZone:'America/New_York',hourCycle:'h23',hour:'2-digit'}}).format(new Date(t));return w==='Sat'||(w==='Fri'&&h>=17)||(w==='Sun'&&h<17)}}
function wkEnd(t){{for(var i=0;i<4;i++){{var d=ymd('America/New_York',new Date(t+i*864e5));if(d[3]==='Sun')return zt('America/New_York',d[0],d[1],d[2],'17:00')}}return t}}
function hm(t,tz){{var o={{hour:'2-digit',minute:'2-digit',hourCycle:'h23'}};if(tz)o.timeZone=tz;return new Date(t).toLocaleTimeString([],o)}}
function dur(ms){{var m=Math.max(0,Math.round(ms/6e4)),d=Math.floor(m/1440),h=Math.floor(m%1440/60);return (d?d+'d ':'')+(h?h+'h ':'')+(d?'':(m%60)+'m')}}
var rws=[].slice.call(b.querySelectorAll('.fx-row[data-k]'));
function tick(){{var n=Date.now(),d0=new Date();d0.setHours(0,0,0,0);d0=+d0;var d1=new Date(d0);d1.setDate(d1.getDate()+1);d1=+d1;var L=d1-d0,we=wk(n),open=[],all=[];
b.querySelector('.fx-clock-main').textContent=hm(n);b.querySelector('.fx-date').textContent=new Date(n).toLocaleDateString(undefined,{{weekday:'short',day:'numeric',month:'short'}});
rws.forEach(function(r){{var sp=spans(r,n).map(function(x){{return wk(x[0])?[wkEnd(x[0]),x[1]]:x}}).filter(function(x){{return x[1]>x[0]}}),cur=null,nx=null;all.push(sp);
sp.forEach(function(x){{if(x[0]<=n&&n<x[1])cur=x;else if(x[0]>n&&!nx)nx=x}});if(cur)open.push(r.querySelector('b').textContent);
r.classList.toggle('open',!!cur);r.querySelector('.fx-clock').textContent=hm(n,r.dataset.tz)+' local';
r.querySelector('.fx-st em').textContent=cur?'Open · '+dur(cur[1]-n)+' left':(nx?'Opens in '+dur(nx[0]-n):'Closed');
var tr=r.querySelector('.fx-track');tr.innerHTML='';sp.forEach(function(x){{var a=Math.max(x[0],d0),z=Math.min(x[1],d1);if(z<=a)return;var i=document.createElement('i');i.style.left=((a-d0)/L*100)+'%';i.style.width=((z-a)/L*100)+'%';if(x===cur)i.className='on';if((z-a)/L>.12){{var e=document.createElement('em');e.textContent=hm(x[0])+' – '+hm(x[1]);i.appendChild(e)}}tr.appendChild(i)}})}});

var st=b.querySelector('.fx-status');st.classList.toggle('live',open.length>0);
st.querySelector('span').textContent=we?'Forex weekend · opens in '+dur(wkEnd(n)-n):open.length>1?open.join(' + ')+' overlap':open.length?open[0]+' session open':'Between sessions';
var nw=b.querySelector('.fx-now'),px=(n-d0)/L;nw.style.left=(px*100)+'%';nw.className='fx-now'+(px<.06?' lo':px>.94?' hi':'');nw.querySelector('em').textContent=hm(n)}}
try{{var tzn=Intl.DateTimeFormat().resolvedOptions().timeZone;b.querySelector('.ss-tz').textContent=tzn.split('/').pop().replace(/_/g,' ')+' time'}}catch(e){{}}
tick();setInterval(tick,30000);
var now=Date.now(),rows=[].slice.call(b.querySelectorAll('.ev-row')),past=null,shown=0,next=null;
rows.forEach(function(r){{var d=new Date(r.dataset.t),hol=r.classList.contains('ev-hol'),tm=r.querySelector('.ev-time');
r.querySelector('.ev-day').textContent=d.toLocaleDateString(undefined,{{weekday:'short',day:'numeric',month:'short'}});
if(!tm.hasAttribute('data-fixed'))tm.textContent=hm(+d);
r.querySelectorAll('.ev-name i[data-t]').forEach(function(x){{x.textContent=hm(+new Date(x.dataset.t))}});
if(hol?new Date(r.dataset.end)<now:d<now){{if(!hol)past=r;return}}if(shown<8){{r.hidden=false;shown++;if(!hol&&!next){{next=d;r.classList.add('next')}}}}}});
if(past){{past.hidden=false;past.classList.add('past')}}
if(next){{var m=Math.round((next-now)/60000),dd=Math.floor(m/1440),h=Math.floor(m%1440/60);b.querySelector('.ev-next-txt').textContent='Next release in '+(dd?dd+'d ':'')+(h?h+'h ':'')+(dd?'':(m%60)+'m')}}
}})();</script>
    <script>(function(){{var b=document.querySelector('.board');var row=b&&b.querySelector('.mv-row');if(!row)return;
var M={mv_js},cur=0,K='be-move',bars=row.querySelector('.mv-bars'),ft=b.querySelector('.mv-foot');
try{{var sv=localStorage.getItem(K);if(sv!==null&&M[+sv])cur=+sv}}catch(e){{}}
function nyOff(d){{var p={{}};new Intl.DateTimeFormat('en-US',{{timeZone:'America/New_York',hourCycle:'h23',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'}}).formatToParts(d).forEach(function(x){{p[x.type]=+x.value}});return (Date.UTC(p.year,p.month-1,p.day,p.hour%24,p.minute)-Math.floor(d/6e4)*6e4)/6e4}}
function pad(n){{return (n<10?'0':'')+n}}
function hm(m){{m=((m%1440)+1440)%1440;return pad(Math.floor(m/60))+':'+pad(m%60)}}
function pts(v){{return v>=100?String(Math.round(v)):v.toFixed(1)}}
function q(s){{return ft.querySelector(s)}}
function draw(){{var m=M[cur],now=new Date(),sh=-now.getTimezoneOffset()-nyOff(now),nm=now.getHours()*60+now.getMinutes(),v=m[3],ok=v.filter(function(x){{return x!=null}}),mx=Math.max.apply(null,ok),srt=ok.slice().sort(function(a,c){{return a-c}}),med=srt[Math.floor(srt.length/2)],t3=srt[srt.length-3],hi=0,cn=null,html='';
v.forEach(function(x,h){{if(x!=null&&x>v[hi])hi=h}});
for(var h=0;h<24;h++){{var st=((h*60+sh)%1440+1440)%1440,on=nm>=st&&nm<st+60||nm+1440<st+60,lab=hm(st)+' – '+hm(st+60),x=v[h];if(on)cn=h;
var pos='left:'+(st/1440*100).toFixed(3)+'%;';
html+=x==null?'<i class="brk" role="listitem" style="'+pos+'" aria-label="'+lab+' daily break"></i>':'<i role="listitem" tabindex="0" class="'+(on?'now':x>=t3?'top':'')+'" style="'+pos+'height:'+Math.max(8,x/mx*100).toFixed(1)+'%" data-l="'+hm(st)+'" data-h="'+h+'" aria-label="'+lab+', '+pts(x)+' points"></i>'}}
bars.innerHTML='<s style="bottom:'+(med/mx*100).toFixed(1)+'%"></s>'+html;
function show(h,label){{var x=v[h];q('.mv-lab').textContent=label;q('.mv-now').textContent=x==null?'Break':pts(x)+' pts';q('.mv-x').textContent=x==null?'CME daily pause':(x/med).toFixed(1)+'× median'}}
function reset(){{cn==null?(q('.mv-lab').textContent='This hour',q('.mv-now').textContent='--',q('.mv-x').textContent=''):show(cn,'This hour')}}
reset();q('.mv-hi').textContent=hm(hi*60+sh);q('.mv-hiv').textContent=pts(v[hi])+' pts';
row.querySelector('.mv-sub').textContent=m[2];
ft.querySelectorAll('.mv-mk button').forEach(function(x){{x.setAttribute('aria-pressed',+x.dataset.i===cur)}});
bars.querySelectorAll('i[data-h]').forEach(function(x){{function f(){{show(+x.dataset.h,x.dataset.l)}}x.onmouseenter=f;x.onfocus=f;x.onclick=f;x.onblur=reset}});bars.onmouseleave=reset}}
ft.querySelectorAll('.mv-mk button').forEach(function(x){{x.onclick=function(){{cur=+x.dataset.i;try{{localStorage.setItem(K,cur)}}catch(e){{}}draw()}}}});
draw();setInterval(draw,60000)}})();</script>
    <script>(function(){{var b=document.querySelector('.board .rk');if(!b)return;
var M={rk_js},cur=1,R=b.querySelector('#rk-risk'),S=b.querySelector('#rk-stop'),K='be-risk',F=[.5,.75,1,1.5,2];
function $(i){{return b.querySelector('#'+i)}}
function usd(v){{return '$'+v.toLocaleString('en-US',{{minimumFractionDigits:v%1?2:0,maximumFractionDigits:2}})}}
function fx(v,t){{var d=t<1?(String(t).split('.')[1]||'').length:0;return (Math.round(v/t)*t).toFixed(d)}}
function save(){{try{{localStorage.setItem(K,JSON.stringify({{m:cur,r:R.value}}))}}catch(e){{}}}}
function calc(){{var m=M[cur],r=parseFloat(R.value)||0,st=parseFloat(S.value)||0,per=st*m[1],n=per>0?Math.floor(r/per+1e-9):0,real=n*per,pc=r>0?Math.round(real/r*100):0;
$('rk-n').textContent=n;$('rk-real').textContent=usd(real);$('rk-pc').textContent=pc+'%';
$('rk-per').textContent=usd(per);$('rk-calc').textContent=(st||0)+' × '+usd(m[1]);$('rk-tick').textContent=usd(m[3]*m[1]);$('rk-tsz').textContent=m[2]+' pts';
$('rk-msg').textContent=!st||!r?'Enter risk and stop':n===0?'One contract is over your risk':'';
var rows=b.querySelectorAll('.rk-tbl tr');[0,1].forEach(function(k){{var tr=rows[k];while(tr.cells.length>1)tr.deleteCell(1);F.forEach(function(f){{var s2=+fx(st*f,m[3]),c=tr.insertCell();c.textContent=k?(s2>0&&r>0?Math.floor(r/(s2*m[1])+1e-9):'-'):(st>0?fx(st*f,m[3]):'-');if(f===1)c.className='on'}})}});save()}}
function pick(i,keep){{cur=i;b.querySelectorAll('.rk-mk button').forEach(function(x){{x.setAttribute('aria-pressed',+x.dataset.i===i)}});if(!keep)S.value=M[i][4];calc()}}
b.querySelectorAll('.rk-mk button').forEach(function(x){{x.onclick=function(){{pick(+x.dataset.i)}}}});R.oninput=calc;S.oninput=calc;
try{{var sv=JSON.parse(localStorage.getItem(K)||'null');if(sv){{if(sv.r)R.value=sv.r;if(M[sv.m]){{pick(sv.m);return}}}}}}catch(e){{}}
pick(1,true)}})();</script>
'''



def door_art(kind):
    """Small illustrations for the three toolkit cards on the homepage."""
    W, H = 320, 104
    grid = ''.join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in (26, 52, 78))
    grid = f'<g class="da-grid">{grid}</g>'
    pts = lambda P: ' '.join(f'{x:.1f},{y:.1f}' for x, y in P)
    if kind == 'tools':
        # Monte Carlo fan: many attempts from one start, a target above, the max loss below
        rnd = random.Random(7)
        top, floor, x0, y0 = 18, 88, 14, 58
        paths = []
        for i in range(9):
            y, P = y0, [(x0, y0)]
            drift = (-0.55, 0.5, -0.25, 0.1, -0.4, 0.35, -0.15, 0.2, -0.7)[i]
            for x in range(x0 + 12, W - 10, 12):
                y = min(max(y + drift + rnd.uniform(-5.5, 5.5), top - 4), floor + 2)
                P.append((x, y))
                if y <= top or y >= floor: break
            paths.append(P)
        win = [(x0, y0)]; y = y0
        for k, x in enumerate(range(x0 + 12, 238, 12)):
            y = max(y - 2.3 + (4.5 if k % 3 == 1 else -1.2), top); win.append((x, y))
        win.append((238, top))
        lose = [(x0, y0)]; y = y0
        for k, x in enumerate(range(x0 + 12, 170, 12)):
            y = min(y + 2.2 + (-4 if k % 3 == 2 else 1), floor); lose.append((x, y))
        lose.append((170, floor))
        body = (f'<line class="da-target" x1="{x0}" y1="{top}" x2="{W - 8}" y2="{top}"/>'
                f'<line class="da-floor" x1="{x0}" y1="{floor}" x2="{W - 8}" y2="{floor}"/>'
                + ''.join(f'<polyline class="da-faint" points="{pts(P)}"/>' for P in paths)
                + f'<polyline class="da-down" points="{pts(lose)}"/>'
                + f'<polyline class="da-gold" points="{pts(win)}"/>'
                + f'<text class="da-lbl live" x="{x0}" y="{top - 6}">target</text>'
                + f'<text class="da-lbl down" x="{x0}" y="{floor + 12}">max loss</text>')
    elif kind == 'research':
        # Equity curve: in-sample in gold, then a dashed split and the forward test in teal
        rnd = random.Random(3)
        split, y, P = 214, 84, []
        for x in range(12, split + 1, 6):
            y = y - 1.55 + rnd.uniform(-3.4, 3.4); P.append((x, y))
        F = [P[-1]]; y = P[-1][1]
        for x in range(split + 6, W - 8, 6):
            y = y - 0.55 + rnd.uniform(-3.6, 3.6); F.append((x, y))
        area = pts(P) + f' {split},{H - 6} 12,{H - 6}'
        body = (f'<polygon class="da-area" points="{area}"/>'
                f'<line class="da-split" x1="{split}" y1="6" x2="{split}" y2="{H - 6}"/>'
                f'<polyline class="da-gold" points="{pts(P)}"/>'
                f'<polyline class="da-live" points="{pts(F)}"/>'
                f'<text class="da-lbl" x="18" y="16">in-sample</text>'
                f'<text class="da-lbl live" x="{split + 8}" y="16">forward</text>')
    else:
        # Pine Script: a strategy on the chart, with entry, stop and target levels
        # Pullback, a tight base, then a breakout that the strategy enters
        oc = [(40, 48), (48, 44), (44, 56), (56, 64), (64, 60), (60, 70), (70, 66), (66, 72),
              (72, 64), (64, 70), (70, 58), (58, 50), (50, 40), (40, 34)]
        cs, x = [], 26
        for k, (o, c) in enumerate(oc):
            hi = min(o, c) - (3 + (k * 7) % 4); lo = max(o, c) + (3 + (k * 5) % 4)
            cs.append((x, o, c, hi, lo)); x += 21
        cs[10] = (cs[10][0], 70, 58, 55, 72)
        entry_x, entry_y = cs[10][0], 62
        bars = ''.join(
            f'<g class="{"da-up" if c < o else "da-dn"}"><line x1="{x}" y1="{hi:.1f}" x2="{x}" y2="{lo:.1f}"/>'
            f'<rect x="{x - 5}" y="{min(o, c):.1f}" width="10" height="{max(abs(c - o), 1.5):.1f}" rx="1.5"/></g>'
            for x, o, c, hi, lo in cs)
        body = (f'<line class="da-target" x1="{entry_x}" y1="{entry_y - 36:.1f}" x2="{W - 8}" y2="{entry_y - 36:.1f}"/>'
                f'<line class="da-entry" x1="{entry_x}" y1="{entry_y:.1f}" x2="{W - 8}" y2="{entry_y:.1f}"/>'
                f'<line class="da-floor" x1="{entry_x}" y1="{entry_y + 18:.1f}" x2="{W - 8}" y2="{entry_y + 18:.1f}"/>'
                + bars
                + f'<path class="da-mark" d="M{entry_x - 5},{entry_y + 30:.1f} l5,-7 l5,7z"/>'
                + f'<text class="da-lbl code" x="12" y="16">//@version=6</text>')
    return (f'<div class="door-art" aria-hidden="true"><svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet">'
            f'{grid}{body}</svg></div>')


def test_art(kind):
    """Illustrations of the tests behind the research. Shapes only, not results."""
    W, H = 320, 104
    grid = '<g class="da-grid">' + ''.join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in (26, 52, 78)) + '</g>'
    pts = lambda P: ' '.join(f'{x:.1f},{y:.1f}' for x, y in P)
    xs = list(range(14, W - 12, 8))
    if kind == 'mc':
        # Many reshuffled trade orders: faint paths, a 5-95% band and the median
        rnd = random.Random(21)
        paths = []
        for _ in range(40):
            y, P = 84.0, []
            for x in xs:
                P.append((x, y)); y += -1.15 + rnd.gauss(0, 3.4)
            paths.append(P)
        q = lambda col, f: sorted(col)[int(f * (len(col) - 1))]
        cols = [[P[i][1] for P in paths] for i in range(len(xs))]
        lo = [(xs[i], q(c, .95)) for i, c in enumerate(cols)]
        hi = [(xs[i], q(c, .05)) for i, c in enumerate(cols)]
        med = [(xs[i], q(c, .5)) for i, c in enumerate(cols)]
        band = pts(hi) + ' ' + pts(lo[::-1])
        body = (f'<polygon class="da-band" points="{band}"/>'
                + ''.join(f'<polyline class="da-faint thin" points="{pts(P)}"/>' for P in paths[:14])
                + f'<polyline class="da-gold" points="{pts(med)}"/>'
                + f'<text class="da-lbl" x="14" y="16">5–95% range</text>'
                + f'<text class="da-lbl gold" x="{W - 12}" y="{med[-1][1] - 8:.1f}" text-anchor="end">median</text>')
    elif kind == 'null':
        # Random-direction null: the real pick must sit beyond 95% of random picks
        import math
        n, x0, bw = 22, 18, 10
        bars = ''
        for i in range(n):
            h = 66 * math.exp(-((i - 8.5) ** 2) / 22) + 3
            bars += f'<rect class="da-hist" x="{x0 + i * bw:.1f}" y="{92 - h:.1f}" width="{bw - 2}" height="{h:.1f}" rx="1.5"/>'
        p95 = x0 + 14.5 * bw
        real = W - 34
        body = (bars
                + f'<line class="da-split" x1="{p95}" y1="14" x2="{p95}" y2="96"/>'
                + f'<text class="da-lbl" x="{p95 - 6}" y="16" text-anchor="end">95%</text>'
                + f'<line class="da-real" x1="{real}" y1="30" x2="{real}" y2="92"/>'
                + f'<text class="da-lbl gold" x="{real}" y="18" text-anchor="middle">real pick</text>'
                + f'<text class="da-lbl" x="{x0}" y="16">random picks</text>')
    elif kind == 'stress':
        # Same trades at 1x, 2x and 3x slippage
        rnd = random.Random(5)
        noise = [rnd.gauss(0, 2.2) for _ in xs]
        curves = []
        for slope in (-1.75, -0.85, 0.05):
            y, P = 82.0, []
            for i, x in enumerate(xs):
                P.append((x, y)); y += slope + noise[i]
            curves.append(P)
        body = (f'<polyline class="da-down" points="{pts(curves[2])}"/>'
                f'<polyline class="da-muted" points="{pts(curves[1])}"/>'
                f'<polyline class="da-gold" points="{pts(curves[0])}"/>'
                + ''.join(f'<text class="da-lbl {c}" x="{W - 4}" y="{P[-1][1] + 3:.1f}" text-anchor="end">{t}</text>'
                          for P, t, c in zip(curves, ('1x', '2x', '3x'), ('gold', '', 'down')))
                + f'<text class="da-lbl" x="14" y="16">slippage</text>')
    else:
        # Frozen rules, run once on four unseen years, after a year of exploring
        hs = (34, 22, 46, 28, 58)
        bars, bw, x0 = '', 44, 26
        for i, h in enumerate(hs):
            cls = 'da-yr-live' if i < 4 else 'da-yr-gold'
            bars += f'<rect class="{cls}" x="{x0 + i * (bw + 12)}" y="{88 - h}" width="{bw}" height="{h}" rx="3"/>'
        split = x0 + 4 * (bw + 12) - 6
        body = (f'<line class="da-split" x1="{split}" y1="8" x2="{split}" y2="96"/>' + bars
                + f'<line class="da-base" x1="14" y1="88" x2="{W - 10}" y2="88"/>'
                + f'<text class="da-lbl live" x="{x0}" y="16">unseen years · run once</text>'
                + f'<text class="da-lbl gold" x="{split + 8}" y="16">explore</text>')
    return (f'<div class="door-art" aria-hidden="true"><svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet">'
            f'{grid}{body}</svg></div>')


def research_art(kind):
    """Small illustrations for the three Research cards. Shapes only, not results."""
    W, H = 320, 104
    grid = '<g class="da-grid">' + ''.join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>' for y in (26, 52, 78)) + '</g>'
    pts = lambda P: ' '.join(f'{x:.1f},{y:.1f}' for x, y in P)
    if kind == 'method':
        # The pipeline: explore, cheap checks, freeze, frozen test, gate
        steps = ('explore', 'checks', 'lock', 'test', 'gate')
        xs = [34 + i * 63 for i in range(5)]
        body = f'<line class="da-rail" x1="{xs[0]}" y1="52" x2="{xs[-1]}" y2="52"/>'
        body += f'<line class="da-rail-on" x1="{xs[0]}" y1="52" x2="{xs[2]}" y2="52"/>'
        for i, (x, t) in enumerate(zip(xs, steps)):
            cls = 'da-node on' if i <= 2 else 'da-node'
            h = 8 if i == 2 else 6
            body += f'<line class="{cls}" x1="{x}" y1="{52 - h}" x2="{x}" y2="{52 + h}"/>'
            body += f'<text class="da-lbl{" gold" if i == 2 else ""}" x="{x}" y="80" text-anchor="middle">{t}</text>'
            body += f'<text class="da-lbl" x="{x}" y="30" text-anchor="middle">0{i + 1}</text>'
        body += f'<path class="da-lock" d="M{xs[2] - 2.5},51 v-2 a2.5,2.5 0 0 1 5,0 v2 M{xs[2] - 3.5},51 h7 v4 h-7 z"/>'
    elif kind == 'backtested':
        # Several strategy families on one chart, each after costs
        rnd = random.Random(17)
        lines = []
        for k in range(6):
            y, P = 66 + rnd.uniform(-14, 14), []
            slope = rnd.uniform(-.45, .55) if k else .6
            for x in range(14, W - 10, 8):
                P.append((x, y)); y = min(max(y - slope + rnd.gauss(0, 2.4), 22), 96)
            lines.append(P)
        body = ''.join(f'<polyline class="da-faint" points="{pts(P)}"/>' for P in lines[1:])
        body += f'<polyline class="da-gold" points="{pts(lines[0])}"/>'
        body += '<text class="da-lbl" x="14" y="16">strategy families · after costs</text>'
    else:
        # Forward test: settings frozen, then new data only
        rnd = random.Random(29)
        start, y, P = 92, 70, []
        for x in range(start, W - 14, 7):
            P.append((x, y)); y = y - .35 + rnd.gauss(0, 2.6)
        body = (f'<line class="da-split" x1="{start}" y1="10" x2="{start}" y2="96"/>'
                f'<rect class="da-shade" x="14" y="10" width="{start - 14}" height="86" rx="3"/>'
                f'<text class="da-lbl" x="22" y="56">fixed</text>'
                f'<polyline class="da-live" points="{pts(P)}"/>'
                f'<text class="da-lbl live" x="{start + 8}" y="16">new data · no changes</text>')
    return (f'<div class="door-art" aria-hidden="true"><svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet">'
            f'{grid}{body}</svg></div>')

def launch_list(kind="band"):
    """Launch-list block. Opens an email for now; swaps to a form when the sign-up backend is live."""
    return f"""<section class="band launch"><div class="wrap"><div class="launch-card reveal">
      <div><span class="eyebrow">Launch list</span>
      <h2>Hear when a <span class="gold">new tool is published.</span></h2>
      <p>One email when a new free indicator or invite-only tool goes live. No signals, no promised results.</p></div>
      <div class="launch-act"><a class="btn primary" href="mailto:hello@badredge.com?subject=Launch%20list&amp;body=Please%20add%20me%20to%20the%20launch%20list.">Join the launch list</a>
      <small>Opens an email to hello@badredge.com</small></div>
    </div></div></section>"""


def lesson_card():
    """Homepage 'One Trading Lesson' card. The build fills in today's lesson so the page
    reads without JavaScript; assets/lessons.js swaps in the visitor's local-date lesson
    and its drawing (_src/lesson_art.py)."""
    L = lessons.LESSONS
    i = lessons.index_for(datetime.date.today())
    topic, head_, body_ = L[i]
    data = [list(x) + [lesson_art.panels(k, L)] + list(lessons.TOOLS.get(k, ("", ""))) for k, x in enumerate(L)]
    href, label = lessons.TOOLS.get(i, ("", ""))
    js = ("/* Generated by _src/build.py from _src/lessons.py and _src/lesson_art.py. Edit those. */\n"
          "(function(){var L=" + json.dumps(data, ensure_ascii=False) + ";\n"
          "var c=document.querySelector('.tlesson');if(!c)return;var d=new Date(),"
          "i=Math.floor((Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())-Date.UTC(" +
          f"{lessons.EPOCH[0]},{lessons.EPOCH[1] - 1},{lessons.EPOCH[2]}" + "))/864e5)%L.length;if(i<0)i+=L.length;"
          "var x=L[i],f={topic:x[0],head:x[1],body:x[2]};"
          "c.querySelectorAll('[data-l]').forEach(function(e){e.textContent=f[e.getAttribute('data-l')];});"
          "var a=c.querySelector('.lsn-figure');if(a)a.innerHTML=x[3];"
          "var t=c.querySelector('.lsn-try');if(t){t.hidden=!x[4];t.href=x[4]||'#';t.textContent=(x[5]||'')+' \u2192';}})();\n")
    open(os.path.join(ROOT, "assets", "lessons.js"), "w").write(js)
    return f"""      <section class="tlesson" aria-labelledby="lsn-h">
        <div class="lsn-top"><h2 id="lsn-h">One trading lesson</h2><span class="lsn-meta" data-l="topic">{esc(topic)}</span></div>
        <p class="lsn-head" data-l="head">{esc(head_)}</p>
        <p class="lsn-body" data-l="body">{esc(body_)}</p>
        <div class="lsn-figure">{lesson_art.panels(i, L)}</div>
        <a class="lsn-try" href="{href or '#'}"{'' if href else ' hidden'}>{esc(label)} &rarr;</a>
        <p class="lsn-foot">Quote of the day <i>·</i> Learned the hard way</p>
      </section>
      <script src="/assets/lessons.js" defer></script>"""


def home():
    body = f"""
<section class="hero">
  <div class="wrap">
    <div class="hero-copy">
      <span class="eyebrow">Independent futures research desk</span>
      <h1>Patience is <span class="gold">a position.</span></h1>
      <p class="lede">A day trader toolkit: free tools to plan risk before the open, and an open record of how trading ideas get tested after costs. Built by a working futures trader. No sign-up, no signals.</p>
      <nav class="hero-links" aria-label="Start here">
        <a href="/tools/indicators/">Indicators <i>&rarr;</i></a>
        <a href="/research/backtested/">Backtests <i>&rarr;</i></a>
        <a href="/tools/">Prop tools <i>&rarr;</i></a>
      </nav>
{lesson_card()}
    </div>
    <div class="hero-visual">
    <div class="moon-stage" aria-hidden="true">
      <svg class="orbit-lines back" viewBox="0 0 540 540"><g mask="url(#orb-back)"><ellipse cx="270" cy="270" rx="258" ry="80" transform="rotate(-12 270 270)"/><ellipse cx="270" cy="270" rx="206" ry="62" transform="rotate(18 270 270)"/></g><defs><mask id="orb-back"><rect width="540" height="270" fill="#fff"/></mask></defs></svg>
      <img class="big-moon" src="/assets/moon.webp" alt="" width="1024" height="1024" decoding="async" fetchpriority="high">
      <svg class="orbit-lines front" viewBox="0 0 540 540"><g mask="url(#orb-front)"><ellipse cx="270" cy="270" rx="258" ry="80" transform="rotate(-12 270 270)"/><ellipse cx="270" cy="270" rx="206" ry="62" transform="rotate(18 270 270)"/></g><defs><mask id="orb-front"><rect y="270" width="540" height="270" fill="#fff"/></mask></defs></svg>
      <span class="rider r1 cdl up" style="--d:0"></span>
      <span class="rider r1 tk" style="--d:-33.3"><b>GC</b></span>
      <span class="rider r1 tk" style="--d:-66.6"><b>NQ</b></span>
      <span class="rider r2 cdl dn" style="--d:-16"></span>
      <span class="rider r2 tk" style="--d:-50"><b>ES</b></span>
      <span class="rider r2 tk" style="--d:-83"><b>YM</b></span>
    </div>
{market_board()}
    </div>
    </div>
  </div>
</section>

{tracker.two_ways(SITE_INDICATORS, tool_art.home())}
<section class="band">
  <div class="wrap">
    <div class="sec-head"><span class="eyebrow">Research</span><h2>Research, tested <span class="gold">in the open.</span></h2>
      <p class="lede">A public log of a futures research desk: the method, every strategy family tested and last year's results after costs. All of it is research and requires forward testing.</p></div>
    {studies.feature_pair()}
    <div class="grid-3">
      <a class="card reveal" href="/research/method/">{research_art('method')}<h3>Method</h3><p>Explore, lock, validate. Random-direction nulls, unseen years and real costs.</p><span class="go">Read the method</span></a>
      <a class="card reveal" href="/research/backtested/">{research_art('backtested')}<h3>Backtests</h3><p>Opening ranges, Initial Balance and more, with last year's results after costs.</p><span class="go">See the backtests</span></a>
      <a class="card reveal" href="/research/under-observation/">{research_art('forward')}<h3>In forward testing</h3><p>Noise-area momentum on MNQ, logged on new data with no changes.</p><span class="go">Read the note</span></a>
    </div>
    <h3 class="tests-title">How every idea gets tested <span class="tests-tag">Illustrations, not results</span></h3>
    <div class="grid-4 tests">
      <div class="card test reveal">{test_art('mc')}<h3>Monte Carlo</h3><p>Thousands of reshuffled trade orders show the range of drawdowns, not only the path you got.</p></div>
      <div class="card test reveal">{test_art('null')}<h3>Random-direction null</h3><p>The search is rerun with random trade directions. The real pick has to beat 95% of them.</p></div>
      <div class="card test reveal">{test_art('stress')}<h3>Cost stress</h3><p>Slippage doubled and tripled, fees raised 50%. The idea has to hold up at higher costs.</p></div>
      <div class="card test reveal">{test_art('years')}<h3>Unseen years</h3><p>One set of settings, run once on four earlier years it was never tuned on.</p></div>
    </div>
  </div>
</section>

{launch_list()}
"""
    return page("/", "Futures strategy research and free prop-firm tools",
                "Free risk tools to plan the trading day, and an open record of how trading ideas get tested after costs. Built by a working futures trader.",
                "/", body)


# Family filter for the indicator gallery. Without JavaScript every card simply stays visible.
IND_FILTER_JS = '''<script>(function(){var bar=document.querySelector('.ind-filter');if(!bar)return;
var cards=document.querySelectorAll('#free-grid .ind-card'),empty=document.querySelector('.ind-empty');
function show(f){var n=0;cards.forEach(function(c){var on=f==='all'||c.getAttribute('data-fam')===f;c.hidden=!on;if(on)n++});
bar.querySelectorAll('button').forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-fam')===f?'true':'false')});if(empty)empty.hidden=n>0}
bar.addEventListener('click',function(e){var b=e.target.closest('button');if(b)show(b.getAttribute('data-fam'))})})();</script>'''


def fam_id(fam):
    return fam.lower().replace(" ", "-")


def ind_cards(items):
    have_img = {f[:-5] for f in os.listdir(os.path.join(ROOT, "assets", "ind")) if f.endswith(".webp")}
    cards = []
    for slug, name, line, tv in items:
        if not tv:
            continue  # unpublished tools stay off the gallery until they are live (Khaled, 22 Dec)
        fam = IND_FAMILY[slug]
        if slug in have_img:
            shot = f'<span class="ind-shot"><img src="/assets/ind/{slug}.webp" alt="{name} on a futures chart" width="960" height="492" loading="lazy" decoding="async"></span>'
        else:
            shot = f'<span class="ind-shot ph" aria-hidden="true"><b>{fam}</b></span>'
        if slug in INVITE_ONLY:
            tag = f'<span class="ind-tag invite">{LOCK_SVG}Invite-only</span>'
            go = "View on TradingView &#8599;"
        else:
            tag = f'<span class="ind-tag">{fam}</span>'
            go = "Open on TradingView &#8599;"
        vid = videos.IND_VIDEO.get(slug)
        watch = videos.card_button(vid) if vid else ""
        cards.append(f"""<div class="ind-card{' has-vid' if vid else ''}" data-fam="{fam_id(fam)}"><a class="ind-main" href="https://www.tradingview.com/script/{tv}/" target="_blank" rel="noopener">
        {shot}
        <div class="ind-body">{tag}<h3>{name}</h3><p>{line}</p><span class="go">{go}</span></div></a>{watch}</div>""")
    return "".join(cards)


LOCK_SVG = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 7V5.2a3 3 0 0 1 6 0V7"/><rect x="3.2" y="7" width="9.6" height="7" rx="1.6"/></svg>'


def invite_band(head=True, panel=False):
    """Invite-only tools: the same cards as the free gallery, with a request-access action."""
    top = f"""<div class="inv-head">
    <div><span class="eyebrow">{f"{len([i for i in INVITE_INDICATORS if i[3]])} tools" if panel else "On request"}</span>
    <h2>Invite-only <span class="gold">tools.</span></h2>
    <p>Closed-source tools on TradingView. Each one counts what happened on the symbol and timeframe you are viewing. The free pass adds all of them to your TradingView username for five trading days.</p></div>
    <div class="inv-act">{PASS_BTN}{PASS_SMALL}</div>
  </div>""" if head else '<h2 class="eyebrow inv-count">Six tools</h2>'
    attrs = ' class="inv acc-panel" id="invite-only" role="tabpanel" aria-labelledby="tab-invite-only"' if panel else ' class="inv" id="invite-only"'
    return f"""<section{attrs}><div class="wrap">
  {top}
  <div class="ind-grid inv-grid">
    {ind_cards(INVITE_INDICATORS)}
  </div>
</div></section>"""


# Free / invite-only switch on the Indicators page (Khaled 26 Dec: tell the two apart at a glance).
# Without JavaScript the tabs are plain anchor links and both panels stay visible.
ACCESS_TABS_JS = '''<script>(function(){var tabs=document.querySelectorAll('.acc-tab');if(!tabs.length)return;
var ids=['free','invite-only'];document.querySelector('.acc').classList.add('js');
function pick(id,push){if(ids.indexOf(id)<0)id='free';tabs.forEach(function(t){var on=t.getAttribute('data-tab')===id;t.setAttribute('aria-selected',on?'true':'false');t.tabIndex=on?0:-1});
ids.forEach(function(i){var p=document.getElementById(i);if(p)p.hidden=i!==id});if(push&&history.replaceState)history.replaceState(null,'','#'+id);
if(push&&acc.classList.contains('stuck')){var h=document.querySelector('.page-head');scrollTo(0,h.offsetTop+h.offsetHeight-64)}}
var acc=document.querySelector('.acc');function st(){acc.classList.toggle('stuck',acc.getBoundingClientRect().top<=65)}addEventListener('scroll',st,{passive:true});st();
tabs.forEach(function(t,n){t.addEventListener('click',function(e){e.preventDefault();pick(t.getAttribute('data-tab'),true)});
t.addEventListener('keydown',function(e){if(e.key==='ArrowRight'||e.key==='ArrowLeft'){var o=tabs[(n+(e.key==='ArrowRight'?1:tabs.length-1))%tabs.length];o.focus();pick(o.getAttribute('data-tab'),true)}})});
pick(location.hash.slice(1),false);window.addEventListener('hashchange',function(){pick(location.hash.slice(1),false)})})();</script>'''


def indicators():
    live = sum(1 for i in FREE_INDICATORS if i[3])
    inv = sum(1 for i in INVITE_INDICATORS if i[3])
    chips = ['<button type="button" data-fam="all" aria-pressed="true">All</button>'] + [
        f'<button type="button" data-fam="{fam_id(fam)}" aria-pressed="false">{fam}</button>' for fam, _ in IND_FAMILIES
        if any(IND_FAMILY[i[0]] == fam and i[3] for i in FREE_INDICATORS)]
    body = f"""
<section class="page-head"><div class="wrap">
  <span class="eyebrow">On TradingView</span>
  <h1><span class="gold">Indicators.</span></h1>
  <p class="lede">Pine Script v6 indicators built from the research families. Open-source ones are free to add from TradingView. Invite-only ones are closed-source and added to your username on request.</p>
  <div class="hero-actions"><a class="btn primary" href="{TV_PROFILE}" target="_blank" rel="noopener">Follow on TradingView</a></div>
</div></section>
<div class="acc"><div class="wrap">
  <div class="acc-tabs" role="tablist" aria-label="Indicator access">
    <a class="acc-tab" href="#free" role="tab" id="tab-free" data-tab="free" aria-controls="free" aria-selected="true">
      <span class="acc-k">Free on TradingView</span>
      <span class="acc-t">Open source <b>{live}</b></span>
      <span class="acc-d">Add from the script page. Code is public.</span></a>
    <a class="acc-tab inv-tab" href="#invite-only" role="tab" id="tab-invite-only" data-tab="invite-only" aria-controls="invite-only" aria-selected="false">
      <span class="acc-k">{LOCK_SVG}Access on request</span>
      <span class="acc-t">Invite-only <b>{inv}</b></span>
      <span class="acc-d">Closed-source desk tools, added to your TradingView username.</span></a>
  </div>
</div></div>
<section class="acc-panel" id="free" role="tabpanel" aria-labelledby="tab-free"><div class="wrap">
  <div class="inv-head free-head"><div><span class="eyebrow">{live} indicators</span><h2>Open-source <span class="gold">indicators.</span></h2></div></div>
  <div class="ind-filter" role="group" aria-label="Filter indicators by family">{"".join(chips)}</div>
  <div class="ind-grid" id="free-grid">
    {ind_cards(FREE_INDICATORS)}
  </div>
  <p class="ind-empty note" hidden>No indicators in this family yet.</p>
  {IND_FILTER_JS}
  <p class="note" style="margin-top:28px;max-width:820px">Markers show what happened on a closed bar. They are not signals, and nothing here is financial advice. Charts are illustrations drawn from each script's own values on real bars.</p>
</div></section>
{invite_band(panel=True)}
{ACCESS_TABS_JS}
{launch_list()}
"""
    return page("/tools/indicators/", "TradingView indicators", "Pine Script v6 indicators for futures traders: free open-source tools for opening ranges, Initial Balance and key levels, and invite-only desk tools.", "/tools/indicators/", body)


def tools_index():
    body = f"""
<section class="page-head"><div class="wrap">
  <span class="eyebrow">Prop-firm simulators</span>
  <h1>Prop <span class="gold">tools.</span></h1>
  <p class="lede">Three Monte Carlo tools for planning evaluations, payouts and position size under trailing drawdown rules. Free, no sign-up, and everything runs in your browser.</p>
</div></section>
<section style="padding-top:24px"><div class="wrap">
  <div class="grid-3">
    {tool_cards()}
  </div>
  <div class="callout" style="margin-top:32px;max-width:820px"><p><strong>Tip:</strong> export your strategy's "List of trades" from the TradingView Strategy Tester and load the CSV. Real trades with real dates keep losing streaks and bad weeks intact, which is where most accounts fail.</p></div>
</div></section>
<section class="band" id="clock"><div class="wrap">
  <a class="ind-feature reveal" href="/tools/clock/">
    <div><span class="eyebrow">Free desk widget</span>
      <h2>Session <span class="gold">clock.</span></h2>
      <p>Sessions, the pre-open hour, candle time left and today's high-impact US release in one strip. Installs on Windows, Mac, iPhone and iPad.</p>
      <span class="btn primary">Get the clock</span></div>
    <img class="cs-dark" src="/assets/clock/strip-dark.webp?v=2" alt="The session clock as a wide strip" width="3000" height="420" loading="lazy" decoding="async">
  </a>
</div></section>
<section class="band" id="indicators"><div class="wrap">
  <a class="ind-feature reveal" href="/tools/indicators/">
    <div><span class="eyebrow">Free on TradingView</span>
      <h2>Free <span class="gold">indicators.</span></h2>
      <p>Open-source Pine Script v6 indicators for TradingView: opening ranges, Initial Balance, key levels and more.</p>
      <span class="btn primary">See the indicators</span></div>
    <img src="/assets/ind/session-opening-range.webp" alt="Session Opening Range indicator on a gold futures chart" width="960" height="492" loading="lazy" decoding="async">
  </a>
</div></section>
"""
    return page("/tools/", "Free prop firm calculators and trading tools", "Free Monte Carlo simulators for prop futures traders: pass odds, payout timing and contract sizing.", "/tools/", body)


def guides_index():
    body = f"""
<section class="page-head"><div class="wrap">
  <span class="eyebrow">Guides</span>
  <h1>Learn the rules that decide the account</h1>
  <p class="lede">Worked examples with diagrams. Each guide ends with a tool to test the idea on your own numbers.</p>
</div></section>
<section style="padding-top:24px"><div class="wrap"><div class="grid-3">
  {guide_cards()}
</div></div></section>
"""
    return page("/guides/", "Futures and prop firm trading guides for beginners", "Beginner guides for futures traders: trailing drawdown, prop evaluation math, contract sizing, opening range breakouts and the initial balance.", "/guides/", body)


def article(path, title, desc, minutes, body_html, tool_href, tool_name, cta=None):
    body_html = re.sub(r"<!--V:(\w+)-->", lambda m: getattr(guide_viz, m.group(1))(), body_html)
    vid = videos.GUIDE_VIDEO.get(path)
    extra = ""
    if vid:
        # The video sits after the first section, before the second heading
        at = [m.start() for m in re.finditer(r"<h2[ >]", body_html)]
        cut = at[1] if len(at) > 1 else len(body_html)
        body_html = body_html[:cut] + videos.facade(vid) + "\n" + body_html[cut:]
        extra = videos.video_jsonld(vid, f"Badr Edge video for the guide: {html.unescape(title)}.")
    cta = cta or f'The <a href="{tool_href}">{tool_name}</a> runs this on your own win rate, averages or TradingView trade list.'
    body = f"""
<header class="article-head"><div class="wrap">
  <a class="eyebrow" href="/guides/" style="text-decoration:none">&larr; Guides</a>
  <h1>{title}</h1>
  <p class="lede">{desc}</p>
  <p class="meta">{minutes}</p>
</div></header>
<article class="prose">
{body_html}
<div class="callout"><p><strong>Test it on your numbers.</strong> {cta}</p></div>
<p class="note">Educational content only, not investment advice. Rules differ by firm and change often, so always check your firm's current rules. Examples use round numbers for clarity.</p>
</article>
"""
    return page(path, title, desc, "/guides/", body, extra)


ARTICLE_DD = """
<p>The <strong>maximum loss limit</strong> is the rule that ends most prop accounts. On most futures evaluations it doesn't sit still. It <em>trails</em> your balance upward, and the type of trail decides how much room is left after a pullback.</p>

<h2>The three types</h2>
<h3>1. Static</h3>
<p>The floor is fixed at your starting balance minus the max loss. On a $50,000 account with a $2,000 limit, the floor is $48,000 forever. Profit you make widens your cushion permanently. This is the most forgiving type and the least common on futures evaluations.</p>

<h3>2. Trailing, end of day</h3>
<p>At the end of each session, the firm looks at your closing balance. If it's a new high, the floor moves up to that high minus the max loss. Intraday swings don't move it. Only the close does.</p>
<table>
  <thead><tr><th>Day</th><th>Closing balance</th><th>Highest close</th><th>Floor</th><th>Cushion</th></tr></thead>
  <tbody>
    <tr><td>Start</td><td>$50,000</td><td>$50,000</td><td>$48,000</td><td>$2,000</td></tr>
    <tr><td>1</td><td>$50,600</td><td>$50,600</td><td>$48,600</td><td>$2,000</td></tr>
    <tr><td>2</td><td>$50,200</td><td>$50,600</td><td>$48,600</td><td>$1,600</td></tr>
    <tr><td>3</td><td>$51,300</td><td>$51,300</td><td>$49,300</td><td>$2,000</td></tr>
    <tr><td>4</td><td>$52,100</td><td>$52,100</td><td>$50,000</td><td>$2,100</td></tr>
  </tbody>
</table>
<p>Notice that on day 2 the cushion shrank to $1,600 even though the account is still up $200. <strong>Your cushion is measured from your best close, not from where you started.</strong></p>
<!--V:dd_trailing-->

<h3>3. Trailing, intraday</h3>
<p>The floor follows your highest balance at any moment, including open profit. If a trade runs +$800 and comes back to breakeven, the floor already moved up $800 and stays there. This is the strictest type: letting winners breathe can shrink your cushion even on trades you don't lose.</p>
<!--V:dd_intraday-->

<h2>When the floor stops: the lock</h2>
<p>Most trailing rules stop trailing once the floor reaches a set level, usually the starting balance (sometimes start plus a small amount). In the table above, the floor hit $50,000 on day 4 and <strong>locks there</strong>. From that point on, every dollar of profit above the max loss is real cushion, and the account behaves like a static one.</p>
<div class="callout"><p>Before the lock, you're playing defense against your own high-water mark. After it, you're playing with a buffer. Most blown accounts die <strong>before</strong> the lock.</p></div>

<h2>Four mistakes that end accounts</h2>
<ol>
  <li><strong>Measuring risk from the starting balance.</strong> After a good run, your real cushion is smaller than the headline max loss. Size from the cushion, not the account size.</li>
  <li><strong>Adding size after a winning day.</strong> A new high raises the floor at the same moment you raise risk. The next normal losing day now costs more cushion.</li>
  <li><strong>Holding open profit on an intraday-trailing account.</strong> Open profit that you give back still moved the floor.</li>
  <li><strong>Ignoring the daily loss limit.</strong> Some firms stop you for the day. Others fail the account. Know which one you're trading.</li>
</ol>

<h2>A quick self-check</h2>
<ul>
  <li>What is my floor <em>right now</em>, in dollars?</li>
  <li>How many average losing trades fit between my balance and that floor?</li>
  <li>Does my drawdown trail at the close or intraday, and where does it lock?</li>
</ul>
<p>If any of the three takes more than a few seconds to answer, check your firm's rules before the next trade.</p>
"""

ARTICLE_MATH = """
<p>Most traders ask "what's my win rate?" when they plan an evaluation. A more useful question is: <strong>how many average losses can I take before the max loss, and how many average wins do I need to reach the target?</strong> Those two numbers decide most outcomes.</p>

<h2>Start with the ratio</h2>
<p>A typical evaluation might ask for a <strong>$3,000 target with a $2,000 max loss</strong>. That's a 1.5 : 1 race: you need to make one and a half times what you're allowed to lose, and the loss limit usually trails behind you.</p>
<p>If your edge were a coin flip with equal wins and losses, a race to +3 before −2 would succeed only about 40% of the time. You need a real edge to reach even odds.</p>

<h2>Translate dollars into trades</h2>
<p>Suppose your strategy wins 50% of the time, with an average win of $180 and an average loss of $120 per contract after costs.</p>
<table>
  <thead><tr><th>Contracts</th><th>Avg loss</th><th>Losses to max loss</th><th>Avg win</th><th>Wins to target</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>$120</td><td>16.7</td><td>$180</td><td>16.7</td></tr>
    <tr><td>3</td><td>$360</td><td>5.6</td><td>$540</td><td>5.6</td></tr>
    <tr><td>6</td><td>$720</td><td>2.8</td><td>$1,080</td><td>2.8</td></tr>
  </tbody>
</table>
<p>At 1 contract the account almost never fails, but it also needs about 17 net winning trades, which can take months. At 6 contracts, three losses in a row (common for any 50% strategy) is enough to end the attempt.</p>
<!--V:math_race-->

<h2>Two ways to fail</h2>
<ul>
  <li><strong>Too big:</strong> a normal losing streak hits the floor before the edge has time to show.</li>
  <li><strong>Too small:</strong> the attempt runs out of time or patience. You reset, pay again, or start forcing trades.</li>
</ul>
<p>The best size is usually in the middle, and it's narrower than people expect. That is exactly what a Monte Carlo simulation finds: it replays thousands of attempts at each size and counts how many pass, fail or stall.</p>
<!--V:math_sweet_spot-->

<h2>Losing streaks are normal, not bad luck</h2>
<p>A strategy that wins 50% of the time will produce a run of <strong>six or more losses in a row</strong> fairly often over a few hundred trades. If six average losses fit inside your cushion, you survive it. If they don't, the streak is the end of the attempt, not a rough patch.</p>
<div class="callout"><p>Rule of thumb: size so that your <strong>worst realistic losing streak</strong> costs no more than about half of your cushion. The other half absorbs slippage, a bad day and the trailing floor moving up.</p></div>

<h2>The hidden rules</h2>
<p>Consistency rules (no single day can be more than a set percentage of total profit) and minimum trading days both stretch the attempt. A big winning day can delay a pass, because you need more profit on other days to dilute it. Model these rules, don't hope around them.</p>

<h2>What to do with this</h2>
<ol>
  <li>Use your <strong>after-cost</strong> averages, not gross.</li>
  <li>Find the size where the pass rate peaks, then consider one size smaller for safety.</li>
  <li>Decide in advance how many sessions you'll give the attempt.</li>
  <li>Stress the plan: what happens if winners are 10% smaller than your backtest?</li>
</ol>
"""

ARTICLE_SIZE = """
<p>Choosing between a micro and a mini contract is a risk decision. The same 5-point move on gold is $50 on a micro and $500 on a full contract. Under a $2,000 trailing max loss, that $500 is a quarter of the limit on one move.</p>
<!--V:size_same_move-->

<h2>Dollars per point</h2>
<table>
  <thead><tr><th>Contract</th><th>Market</th><th>$ per point</th><th>Tick</th><th>$ per tick</th></tr></thead>
  <tbody>
    <tr><td>MGC</td><td>Micro Gold</td><td>$10</td><td>0.10</td><td>$1.00</td></tr>
    <tr><td>GC</td><td>Gold</td><td>$100</td><td>0.10</td><td>$10.00</td></tr>
    <tr><td>MES</td><td>Micro S&amp;P 500</td><td>$5</td><td>0.25</td><td>$1.25</td></tr>
    <tr><td>ES</td><td>E-mini S&amp;P 500</td><td>$50</td><td>0.25</td><td>$12.50</td></tr>
    <tr><td>MNQ</td><td>Micro Nasdaq-100</td><td>$2</td><td>0.25</td><td>$0.50</td></tr>
    <tr><td>NQ</td><td>E-mini Nasdaq-100</td><td>$20</td><td>0.25</td><td>$5.00</td></tr>
    <tr><td>MYM</td><td>Micro Dow</td><td>$0.50</td><td>1</td><td>$0.50</td></tr>
    <tr><td>YM</td><td>E-mini Dow</td><td>$5</td><td>1</td><td>$5.00</td></tr>
  </tbody>
</table>
<p>Contract specs are set by the exchange and can change. Check your broker's specs before trading.</p>

<h2>Size from the stop, not the account</h2>
<p>Work backwards from the dollar loss you can accept on one trade:</p>
<p><strong>Contracts = (risk per trade in $) ÷ (stop in points × $ per point)</strong></p>
<p>Example: you accept $150 of risk on a gold trade with a 6-point stop. On MGC that's 6 × $10 = $60 per contract, so 2 contracts ($120). On GC, one contract would risk $600, four times your limit. On a small account, micros are often the only way to size correctly.</p>

<h2>The buffer ladder</h2>
<p>Under a trailing max loss, the right size changes as your <strong>buffer</strong> (balance minus floor) changes. A simple ladder:</p>
<ol>
  <li>Pick a block size, for example $700 of buffer per contract.</li>
  <li>Each morning, contracts = buffer ÷ block, rounded down, with a minimum of 1.</li>
  <li>When the buffer grows, size grows. After a drawdown, size shrinks automatically.</li>
</ol>
<table>
  <thead><tr><th>Buffer</th><th>Block $700</th><th>Block $500</th></tr></thead>
  <tbody>
    <tr><td>$1,200</td><td>1</td><td>2</td></tr>
    <tr><td>$2,000</td><td>2</td><td>4</td></tr>
    <tr><td>$3,500</td><td>5</td><td>7</td></tr>
  </tbody>
</table>
<!--V:size_ladder-->
<p>The ladder does what discipline often doesn't: it cuts size after losses and only adds it when the account has earned the room.</p>
<div class="callout"><p>The block size is the key number. Too small and a normal losing streak breaches the floor. Too large and the account grows slowly. The Contract Sizing tool searches for the smallest block that keeps your breach chance under a limit you choose.</p></div>

<h2>Don't forget costs</h2>
<p>Commission and slippage are charged per contract, so they scale with size. One tick of slippage on MNQ is $0.50, but over hundreds of trades and several contracts it adds up. Always test your size with costs included.</p>
"""

ARTICLE_ORB = """
<p>The first minutes after a market opens are often the busiest of the session. An <strong>opening range breakout</strong>, or ORB, uses that burst of activity as a map: mark where price traded early, then watch what happens when it leaves that area.</p>

<h2>The opening range</h2>
<p>The opening range is simply the <strong>highest and lowest price of the first few minutes</strong> after a session opens. Common choices are the first 5, 15 or 30 minutes. For US index futures, many traders use the New York stock market open at 9:30 ET.</p>
<p>Once that time is up, the two levels are fixed for the day. Everything after is measured against them.</p>
<!--V:orb_breakout-->

<h2>What counts as a breakout</h2>
<p>A breakout is price moving <strong>outside</strong> the range. Traders define it in one of two ways, and the choice matters:</p>
<ul>
  <li><strong>Touch:</strong> price trades one tick beyond the high or low. Earlier, but it catches more false moves.</li>
  <li><strong>Close:</strong> a candle closes beyond the level. Slower, but it filters some quick spikes.</li>
</ul>
<p>A break above the high is read as buyers in control for now. A break below the low is the mirror image.</p>

<h2>Where the risk sits</h2>
<p>The range also gives a natural place for a stop. Two common references are <strong>the other side of the range</strong> or <strong>its midpoint</strong>.</p>
<p>That makes the range height your risk per contract. In the chart, the range is 40 points. On Micro Nasdaq (MNQ, $2 a point) a stop at the other side costs $80 per contract before costs. On the full contract (NQ, $20 a point) the same stop costs $800. A wide opening range means a wide stop, so size goes down, not up.</p>

<h2>Most of the work is in the false breaks</h2>
<!--V:orb_false-->
<p>Price often pokes out of the range and comes straight back. No rule removes this. What separates one ORB plan from another is how it handles these moments: where the stop sits, whether it trades a second break, and when it stops for the day.</p>

<h2>Decide these before you test</h2>
<ol>
  <li><strong>Market and session.</strong> Gold, Nasdaq and the Dow behave differently, and so do the Asia, London and New York opens.</li>
  <li><strong>Range length.</strong> 5, 15 or 30 minutes.</li>
  <li><strong>Entry trigger.</strong> Touch or close, and which side or both.</li>
  <li><strong>Stop.</strong> Other side, midpoint or a fixed number of points.</li>
  <li><strong>Exit.</strong> A target, a trailing stop or a time of day.</li>
  <li><strong>Cut-off.</strong> The latest time a new trade is allowed.</li>
</ol>
<div class="callout"><p>ORB is a framework, not an edge. Whether any version works depends on the market, the exact rules and costs, and it changes over time. Write the rules down, test them after costs, and forward test before risking money. The desk's own ORB research is in <a href="/research/#families">Research</a>.</p></div>
"""

ARTICLE_IB = """
<p>The <strong>initial balance</strong>, or IB, is the price range of the <strong>first hour</strong> of the main trading session. It comes from market-profile trading and is one of the simplest ways to get a map of the day.</p>

<h2>How to mark it</h2>
<ol>
  <li>Pick the session. For US index futures this is usually 9:30 to 10:30 ET.</li>
  <li>When the hour ends, mark the <strong>IB high</strong> and <strong>IB low</strong>.</li>
  <li>The distance between them is the <strong>IB range</strong>.</li>
</ol>
<!--V:ib_chart-->

<h2>Range extension</h2>
<p>When price trades beyond the IB high or low after the first hour, that is a <strong>range extension</strong>. Some traders also draw lines at <strong>1× or 2× the IB range</strong> beyond the high and low, as reference points for how far the day has stretched. They are reference points, not targets.</p>

<h2>Narrow and wide IBs</h2>
<p>Traders compare today's IB with recent days:</p>
<ul>
  <li><strong>Narrow IB:</strong> the first hour was quiet. Many traders watch these days for an extension later, because little of a normal day's range has been used.</li>
  <li><strong>Wide IB:</strong> the first hour already moved a lot. The stop for a breakout is wider, and a lot of the day's usual range may be spent.</li>
</ul>
<p>Neither one tells you direction. They only describe how much room the day has used.</p>

<h2>Three ways a day can treat the IB</h2>
<!--V:ib_day_types-->
<p>Some days never leave the IB. Some extend in one direction and keep going. Others break one side, fail and run to the other. Seeing these three shapes makes it easier to read a chart without forcing a trade.</p>

<h2>IB and ORB, side by side</h2>
<table>
  <thead><tr><th></th><th>Opening range (ORB)</th><th>Initial balance (IB)</th></tr></thead>
  <tbody>
    <tr><td>Window</td><td>First 5 to 30 min</td><td>First 60 min</td></tr>
    <tr><td>Range size</td><td>Smaller</td><td>Larger</td></tr>
    <tr><td>Stop to the other side</td><td>Tighter</td><td>Wider</td></tr>
    <tr><td>Trades per day</td><td>Earlier, more often</td><td>Later, fewer</td></tr>
  </tbody>
</table>
<p>Both mark early levels and watch for price to leave them. The IB simply waits longer, so its levels hold more of the session's early trading.</p>
<div class="callout"><p>The IB is a way to read the day, not a signal. Any rule built on it needs to be written down, tested after costs and forward tested. The desk's IB research is in <a href="/research/families/initial-balance/">Research</a>.</p></div>
"""


def pine():
    body = f"""
<section class="page-head"><div class="wrap">
  <span class="eyebrow">Invite-only</span>
  <h1>Pine <span class="gold">Scripts.</span></h1>
  <p class="lede">Closed-source Pine Script v6 tools on TradingView, built from the same research as the free indicators. Access is added to your TradingView username on request.</p>
  <div class="hero-actions">
    {PASS_BTN}
    <a class="hero-link" href="{TV_PROFILE}" target="_blank" rel="noopener">Follow on TradingView <i>&rarr;</i></a>
  </div>
  <p class="note">The pass adds every invite-only tool to your TradingView username for five trading days. No card.</p>
</div></section>
{invite_band(head=False)}
<section><div class="wrap">
  <h2 class="inv-steps-h">How access <span class="gold">works.</span></h2>
  <ol class="inv-steps">
    <li><b>1</b><span>Ask for the free pass with your TradingView username.</span></li>
    <li><b>2</b><span>Access is added to that username within 2 trading days.</span></li>
    <li><b>3</b><span>Open TradingView, Indicators, Invite-only scripts. Nothing to install.</span></li>
  </ol>
  <ul class="pine-points inv-points">
    <li class="reveal"><b>Measured on your chart</b><span>Each tool counts what happened on the symbol and timeframe you are viewing.</span></li>
    <li class="reveal"><b>A tool, not a signal service</b><span>No trade calls, no alerts to follow and no promised results. Not financial advice.</span></li>
  </ul>
  <div class="inv-close">{PASS_BTN}{PASS_SMALL}</div>
</div></section>
"""
    return page("/pine/", "Invite-only Pine Scripts", "Invite-only Pine Script v6 tools for TradingView: Gold Hours, Value Area Desk, ORB and IB Desk and more. Access on request.", "/pine/", body)


def about():
    body = f"""
<section class="page-head about-head"><div class="wrap">
  <div class="about-intro">
    <h1>Who is behind <span class="gold">Badr Edge.</span></h1>
    <p class="lede">Badr Edge is the independent research desk of Badr, a futures trader who has traded live for more than three years, across prop firms and personal brokerage accounts.</p>
  </div>
  <figure class="about-portrait"><img src="/assets/profile.webp" width="640" height="640" alt="Badr Edge profile picture: Badr's portrait, half photo and half gold mesh, with the gold moon in the corner" decoding="async" fetchpriority="high"></figure>
</div></section>


<article class="prose" style="max-width:820px;padding-top:40px;padding-bottom:0">
  <h2>The record</h2>
  <p>No P&amp;L screenshots here. The process has been checked by the people with the most reason to doubt it: the firms that pay out on it.</p>
  <div class="record">
    <div class="record-cell record-hero"><span class="record-k">Documented prop-firm payouts</span><b>$300K+</b><span>Paid out by four firms since 2025, passing $300,000 in November 2026. Firm-issued certificates are on file.</span></div>
    <div class="record-cell"><span class="record-k">Live-funded</span><b>4 firms</b><span>Promoted from evaluation to live funded accounts at four prop firms.</span></div>
    <div class="record-cell"><span class="record-k">Live-capital program</span><b>Selected</b><span>Chosen by a prop firm for its live-capital trading program in 2026.</span></div>
    <div class="record-cell"><span class="record-k">Payouts received</span><b>4 firms</b><span>Paid out by four different prop firms since 2025.</span></div>
    <div class="record-cell"><span class="record-k">Verification</span><b>Originals on file</b><span>Firm-issued certificates, with personal and account details removed.</span></div>
  </div>
  <p class="note">Prop-firm payouts are paid under each firm's own rules, often from simulated accounts. They are not investment returns, they are not an offer, and they don't predict anyone's future results.</p>

  <h2>How Badr trades</h2>
  <p>Badr trades live and builds rule-based strategies, which are tested before use and run under fixed risk limits. Most of the trading runs through prop firms: passing evaluations, trading funded accounts under each firm's drawdown rules and moving up to live funded accounts at four firms, with selection for a live-capital trading program. Alongside the prop accounts, Badr trades personal CFD brokerage accounts.</p>
  <p>Execution is a discretionary candlestick price-action process, built over two years and traded mostly in gold and US index futures across the Asia, London and New York sessions.</p>

  <h2>Focus</h2>
</article>
<section style="padding:20px 0 0"><div class="wrap" style="max-width:820px">
  <div class="focus">
    <div><b data-n="01">Futures trading</b><span>Gold and index micros, session by session.</span></div>
    <div><b data-n="02">Strategy research</b><span>Systematic ideas, written as rules before they are tested.</span></div>
    <div><b data-n="03">Quantitative analysis</b><span>Random-direction nulls, unseen years, many-tests corrections.</span></div>
    <div><b data-n="04">Backtesting</b><span>Pine Script v6, checked trade by trade against an independent replica.</span></div>
    <div><b data-n="05">Risk management</b><span>Size to the drawdown the account can survive, not the target.</span></div>
    <div><b data-n="06">Execution</b><span>Costs, slippage and fills treated as part of the strategy.</span></div>
  </div>
</div></section>
<article class="prose" style="max-width:820px;padding-top:32px">
  <h2>Why it exists</h2>
  <p>The prop-firm world is loud: screenshots of wins, promises of fast funding, strategies sold on perfect backtests. Little of it answers the questions that decide whether an account survives. How big is my real cushion today? How many losses in a row can this size take? Does my edge still look like the one I planned with?</p>
  <p>Every tool here started as something built for real accounts. The research is published in the open, and all of it requires forward testing.</p>
  <p>The channel follows the same rule. See <a href="/about/videos/">how the videos are made</a>.</p>

  <h2>The name</h2>
  <p>Badr is Arabic for the full moon: the night you can see the whole picture. The edge is the process, not a promise of results.</p>
  <p class="sign">{MARK}<span><b>Badr</b>Badr Edge</span></p>

  <h2>Get in touch</h2>
  <p>Feedback, bug reports and tool ideas: <a href="mailto:hello@badredge.com">hello@badredge.com</a>.</p>
  <p class="note">Past payouts and trading results do not predict future results. Badr Edge does not manage money, offer signals or give investment advice. See the <a href="/legal/disclaimer/">disclaimer</a>.</p>
</article>
"""
    return page("/about/", "Who is behind Badr Edge", "Who is behind Badr Edge: the independent futures research desk behind Badr Edge, built on more than three years of live trading and $300K+ in prop-firm payouts.", "/about/", body)



def about_videos():
    steps = [
        ("The question", "I pick one claim I hear repeated, or one you sent me."),
        ("The test", "I write the rules down first, then run them on market data. Costs are included. Losing results stay in."),
        ("The script", "Every number in the script is checked against the test before it is recorded."),
        ("The voice", "It is my own voice, cloned with my consent, so I can publish while I trade."),
        ("The pictures", "Charts are drawn from the same data the test used. Nothing is stock footage."),
        ("The limits", "One year of data is a map of the past. It is research and education, never a signal or advice."),
    ]
    cells = "".join(f'<div><b data-n="{i:02d}">{t}</b><span>{x}</span></div>' for i, (t, x) in enumerate(steps, 1))
    body = f"""
<section class="page-head"><div class="wrap">
  <span class="eyebrow">The channel</span>
  <h1>How these videos <span class="gold">are made.</span></h1>
  <p class="lede">Every Badr Edge video starts with a question traders argue about and ends with a count.</p>
</div></section>
<section style="padding:20px 0 0"><div class="wrap" style="max-width:820px">
  <div class="focus">{cells}</div>
</div></section>
<article class="prose" style="max-width:820px;padding-top:32px">
  <h2>Who makes them</h2>
  <p>I'm Badr. I choose the questions, run the tests and stand behind every number. I trade during the day, so I don't film. The voice you hear is my own, and the charts come from my own data. More on <a href="/about/">who is behind Badr Edge</a>.</p>
  <p class="sign">{MARK}<span><b>Badr</b>Badr Edge</span></p>
  <p class="note">Badr Edge does not manage money, offer signals or give investment advice. See the <a href="/legal/disclaimer/">disclaimer</a>.</p>
</article>
"""
    return page("/about/videos/", "How these videos are made", "How Badr Edge videos are made: one question, a written test on market data, numbers checked before recording, narrated in Badr's own cloned voice.", "/about/", body)


def legal_disclaimer():
    body = f"""
<header class="article-head"><div class="wrap"><span class="eyebrow">Legal</span><h1>Disclaimer</h1><p class="meta">Updated {UPDATED}</p></div></header>
<article class="prose">
<h2>Educational purposes only</h2>
<p>All content on badredge.com, including tools, simulations, articles, code examples and any other material, is provided for general educational and informational purposes only. It is not investment, financial, legal or tax advice, and it is not a recommendation or solicitation to buy, sell or hold any security, futures contract, currency or other instrument.</p>
<h2>No offer of financial services</h2>
<p>Badr Edge does not manage money, execute trades, provide signals or offer personalised advice. Nothing on this site should be read as an offer of any regulated financial service in any jurisdiction.</p>
<h2>Hypothetical results</h2>
<p>Simulations and examples are hypothetical. They are based on inputs and assumptions that you or the author provide, and they have inherent limitations. They do not reflect real trading, do not account for every market condition, and cannot predict future results. Hypothetical performance is not indicative of future performance.</p>
<h2>Risk</h2>
<p>Trading futures, options, CFDs and other leveraged products involves substantial risk of loss and is not suitable for every investor. You can lose more than your initial deposit. Only trade with capital you can afford to lose, and consider seeking advice from a licensed professional.</p>
<h2>Third parties</h2>
<p>Names of prop firms, brokers, exchanges and platforms are used only to describe rule styles or compatibility. Badr Edge is not affiliated with, endorsed by or sponsored by any of them. Firm rules change often, and presets may be out of date. Always check the firm's current rules.</p>
<h2>No warranty</h2>
<p>The tools are provided "as is" without warranty of any kind. They may contain errors. You are solely responsible for your trading decisions and for verifying any output before relying on it.</p>
<h2>Contact</h2>
<p><a href="mailto:hello@badredge.com">hello@badredge.com</a></p>
</article>
"""
    return page("/legal/disclaimer/", "Disclaimer", "Badr Edge disclaimer: educational content only, not investment advice; hypothetical simulations.", "", body)


def desk():
    n = len([i for i in INVITE_INDICATORS if i[3]])
    form = f'<a class="btn primary" href="{PASS_FORM}" target="_blank" rel="noopener" data-ev="pass_request">Request the free pass</a>'
    body = f"""
<section class="page-head"><div class="wrap">
  <span class="eyebrow">Free pass</span>
  <h1>Five trading days of the <span class="gold">invite-only tools.</span></h1>
  <p class="lede">Give your TradingView username and every invite-only tool is added to it for five trading days, Monday to Friday. No card and no account to create.</p>
  <div class="hero-actions">
    {form}
    <a class="hero-link" href="{TV_PROFILE}" target="_blank" rel="noopener">See them on TradingView <i>&rarr;</i></a>
  </div>
  <p class="note">Opens a short form: your TradingView username, an email and two optional questions. Access is added within 2 trading days.</p>
</div></section>
{invite_band(head=False)}
<section><div class="wrap">
  <h2 class="inv-steps-h">How the pass <span class="gold">works.</span></h2>
  <ol class="inv-steps">
    <li><b>1</b><span>Send the form with your TradingView username.</span></li>
    <li><b>2</b><span>Access is added to that username within 2 trading days.</span></li>
    <li><b>3</b><span>Open TradingView, Indicators, Invite-only scripts. Nothing to install.</span></li>
  </ol>
  <ul class="pine-points inv-points">
    <li class="reveal"><b>It ends by itself</b><span>After the fifth trading day the access stops. Nothing is charged and there is nothing to cancel.</span></li>
    <li class="reveal"><b>Measured on your chart</b><span>Each tool counts what happened on the symbol and timeframe you are viewing.</span></li>
    <li class="reveal"><b>A tool, not a signal service</b><span>No trade calls, no alerts to follow and no promised results. Not financial advice.</span></li>
  </ul>
  <div class="inv-close">{form}<small>Your username and email are used only to add access and to reply to you. See <a href="/legal/privacy/">Privacy</a>.</small></div>
</div></section>
{desk_plans()}"""
    return page("/desk/", "Free 5-day pass to the invite-only tools", f"A free 5-day pass to the {n} invite-only Badr Edge tools on TradingView. Give your TradingView username; no card and no account.", "/pine/", body)


def legal_privacy():
    body = f"""
<header class="article-head"><div class="wrap"><span class="eyebrow">Legal</span><h1>Privacy</h1><p class="meta">Updated {UPDATED}</p></div></header>
<article class="prose">
<h2>The short version</h2>
<p>Badr Edge doesn't ask you to create an account, doesn't use advertising trackers and doesn't sell data.</p>
<h2>Visitor statistics</h2>
<p>The site counts visits with Google Analytics: which pages are opened, the country, and the site a visitor came from. Advertising features are switched off, so nothing is used to target ads at you. For visitors in the EEA, the UK and Switzerland no analytics cookie is set. Browsers that send Global Privacy Control or Do Not Track are not counted.</p>
<h2>Files you load into the tools</h2>
<p>Trade lists (CSV, Excel or pasted text) are processed entirely in your browser. They are not uploaded to any server.</p>
<h2>Browser storage</h2>
<p>The tools save your settings and loaded trade lists in your own browser's local storage so they're there next time. This stays on your device. You can clear it at any time through your browser settings.</p>
<h2>Hosting</h2>
<p>The site is hosted on Cloudflare. Like any web host, Cloudflare processes basic technical data (such as IP addresses) to deliver pages and protect the site from abuse. See Cloudflare's privacy policy for details.</p>
<h2>Third-party resources</h2>
<p>Some tool pages load fonts from Google Fonts and code libraries from a public CDN (cdnjs). Those providers receive standard request data when your browser fetches them.</p>
<h2>Videos</h2>
<p>Guide and indicator pages show a still image from YouTube for each video. The YouTube player loads only when you press play, using YouTube's privacy-enhanced mode (youtube-nocookie.com). From then on YouTube's own privacy policy applies to the video.</p>
<h2>Free pass requests</h2>
<p>The free 5-day pass is requested through a Google Form. It asks for your TradingView username and an email address, and optionally which market you trade and where you heard about us. The username is used to add access on TradingView. The email is used to reply to you about your access and about paid access when it opens. Neither is sold or shared. Google stores the answers under its own privacy policy. To have yours deleted, email hello@badredge.com.</p>
<h2>Email</h2>
<p>If you email hello@badredge.com, your message is used only to reply to you.</p>
<h2>Contact</h2>
<p><a href="mailto:hello@badredge.com">hello@badredge.com</a></p>
</article>
"""
    return page("/legal/privacy/", "Privacy", "Badr Edge privacy: no accounts, no ad trackers; tool data stays in your browser; what the free pass form collects.", "", body)


def faq():
    qa = [
        ("What is Badr Edge?", "The public side of a working futures trader's desk: the tools, guides and testing habits used to plan and review trading, shared for free. It isn't a signal service, a course or a fund."),
        ("Is it free?", "Yes. The tools and guides need no account, no paywall and no trial."),
        ("Is my data uploaded anywhere?", "No. The tools run in your browser. Files you load are read on your device, and settings are saved only in your own browser's storage. Details are in the <a href=\"/legal/privacy/\">privacy note</a>."),
        ("Do you sell signals or courses?", "No. There are no signals, alerts or courses here. Our <a href=\"/pine/\">invite-only tools</a> are measurement tools, not trade calls."),
        ("Is any of this financial advice?", "No. Everything here is educational. Simulations are hypothetical and rely on the inputs you give them. Your trading decisions are your own. See the <a href=\"/legal/disclaimer/\">disclaimer</a>."),
    ]
    items = "\n".join(f"<h2>{q}</h2>\n<p>{a}</p>" for q, a in qa)
    body = f"""
<header class="article-head"><div class="wrap"><span class="eyebrow">Help</span><h1>FAQ</h1></div></header>
<article class="prose">
{items}
<h2>Something else?</h2>
<p><a href="mailto:hello@badredge.com">hello@badredge.com</a></p>
</article>
"""
    return page("/faq/", "FAQ", "Badr Edge FAQ: what the site is, what is free, where your data stays, and why nothing here is advice.", "", body)


def not_found():
    body = """
<section class="page-head" style="padding:120px 0"><div class="wrap" style="align-items:flex-start">
  <span class="eyebrow">404</span>
  <h1>This page is <span class="gold">off the chart.</span></h1>
  <p class="lede">The page you're looking for doesn't exist or has moved.</p>
  <div class="hero-actions"><a class="btn primary" href="/">Back to home</a><a class="btn" href="/tools/">Open the tools</a></div>
</div></section>
"""
    path = "/404.html"
    out = os.path.join(ROOT, "404.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(head("Page not found", "Page not found.", "/404.html", '<meta name="robots" content="noindex">\n') + header("") + body + footer())
    return None


def clock():
    """Session clock: the desk widget as a free tool. /tools/clock/ explains it, /tools/clock/app/ is the installable widget."""
    d = os.path.join(ROOT, "tools", "clock")
    os.makedirs(os.path.join(d, "app"), exist_ok=True)
    cal = json.load(open(os.path.join(ROOT, "_src", "calendar.json"), encoding="utf-8"))
    feed = json.dumps({"events": cal["events"], "holidays": cal["holidays"]}, separators=(",", ":"), ensure_ascii=False)
    widget = open(os.path.join(ROOT, "_src", "clock", "widget.html"), encoding="utf-8").read()
    tm = json.load(open(os.path.join(ROOT, "_src", "data", "typical_move.json"), encoding="utf-8"))
    typical = json.dumps({"as_of": tm["as_of"], "markets": tm["markets"]}, separators=(",", ":"))
    open(os.path.join(d, "app", "index.html"), "w", encoding="utf-8").write(widget.replace("{{CAL}}", feed).replace("{{TM}}", typical))
    open(os.path.join(d, "calendar.json"), "w", encoding="utf-8").write(feed + "\n")   # the widget re-reads this twice a day
    json.dump({"name": "Badr Edge Clock", "short_name": "Clock", "description": "Sessions, pre-open hour, candle time left and high-impact US releases.",
               "start_url": "/tools/clock/app/", "scope": "/tools/clock/", "display": "standalone",
               "background_color": "#07080a", "theme_color": "#07080a",
               "icons": [{"src": "/assets/clock/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
                         {"src": "/assets/clock/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]},
              open(os.path.join(d, "manifest.json"), "w"), indent=1)
    open(os.path.join(d, "sw.js"), "w").write("""// Keeps the clock working offline. Network first, so a new version or calendar is picked up on the next open.
const C = 'be-clock-v4';
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(['/tools/clock/app/', '/tools/clock/calendar.json'])).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('be-clock-') && n !== C).map(n => caches.delete(n)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || !u.pathname.startsWith('/tools/clock/')) return;
  e.respondWith(fetch(e.request).then(r => { const copy = r.clone(); caches.open(C).then(c => c.put(e.request, copy)); return r; })
    .catch(() => caches.match(e.request, { ignoreSearch: true })));
});
""")
    body = """
<section class="page-head"><div class="wrap">
  <span class="eyebrow">Free tool</span>
  <h1>Session clock</h1>
  <p class="lede">Your local time, the session that is open or next, the hour before its open, the time left in the 1H and 4H candles, and today's high-impact US release. Free, no sign-up, works offline.</p>
  <p style="margin-top:22px"><a class="btn primary" href="/tools/clock/app/">Open the clock</a></p>
</div></section>
<section style="padding-top:8px"><div class="wrap">
  <a class="clock-shot reveal" href="/tools/clock/app/" aria-label="Open the clock">
    <img class="cs-dark" src="/assets/clock/strip-dark.webp?v=2" alt="The session clock as a wide strip: time, New York session with its pre-open hour countdown, 1H and 4H candle timers, and the next high-impact release" width="3000" height="420" decoding="async">
    <img class="cs-light" src="/assets/clock/strip-light.webp?v=2" alt="The same clock in the light theme" width="3000" height="420" decoding="async">
  </a>
  <div class="grid-3" style="margin-top:28px">
    <div class="card reveal"><span class="tagline">Windows</span><h3>Install from Chrome or Edge</h3><p>Open the clock and press Install. It gets its own window and a taskbar icon. Float on top keeps a small copy above your charts.</p></div>
    <div class="card reveal"><span class="tagline">Mac</span><h3>Add it to the Dock</h3><p>In Safari, choose File, then Add to Dock. In Chrome or Edge, press Install. Float on top works in Chrome and Edge.</p></div>
    <div class="card reveal"><span class="tagline">iPhone and iPad</span><h3>Add to Home Screen</h3><p>Open the clock in Safari, tap Share, then Add to Home Screen. It opens full screen like an app.</p></div>
  </div>
  <div class="callout" style="margin-top:32px;max-width:820px">
    <p><strong>How it counts.</strong> Session opens are exchange opens in each market's own time: Tokyo 09:00, London 08:00, New York 09:30. Clock changes in London and New York are handled for you. The pre-open hour is the 60 minutes before each open. It is not the initial balance, which is the first hour after the open. Release dates come from the official BLS, BEA, Census and Federal Reserve schedules. Resize the window to switch between the strip and three tiles. Light or dark follows your device.</p>
    <p style="margin-top:12px"><strong>Make it yours.</strong> Hover the clock and press the settings icon in the corner: 12 or 24 hour time, your time zone, which sessions to show, theme, and alerts for a session open, the end of the pre-open hour, or five minutes before a release. Click the release tile for this week and next. Under the 1H candle is the usual high-to-low range for this hour over the last 12 months, for gold, the S&amp;P 500, the Nasdaq or the Dow. It is a past median, not a forecast.</p>
  </div>
  <p class="ev-src-note" style="margin-top:18px">A clock and a calendar. Not a signal and not investment advice.</p>
</div></section>
"""
    return page("/tools/clock/", "Session clock", "A free desk clock for traders: local time, the open session, the hour before its open, 1H and 4H candle time left, and today's high-impact US release.", "/tools/", body)


def statics(paths):
    urls = [p for p in paths if p] + ["/tools/pass/", "/tools/payout/", "/tools/sizing/"]
    today = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
    sm += "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm)
    # Old /research/graveyard/ URLs: server-side 301s, plus stub pages in case _redirects is not applied.
    open(os.path.join(ROOT, "_redirects"), "w").write(
        "/indicators /tools/indicators/ 301\n/indicators/ /tools/indicators/ 301\n/research/graveyard /research/backtested/ 301\n/research/graveyard/ /research/backtested/ 301\n/research/graveyard/* /research/backtested/:splat 301\n/research/lessons /research/ 301\n/research/lessons/ /research/ 301\n/research/profitable-backtests/paper.pdf /research/profitable-backtests/files/do-profitable-backtests-survive.pdf 302\n"
        + "".join(f"/research/backtested/{f['slug']}/ {research.family_url(f['slug'])} 301\n" for f in research.FAMILIES if not research.has_results(f["slug"]))
        # Renamed families: old addresses keep working
        + "".join(f"/research/{sec}/{o}/ /research/{sec}/{n}/ 301\n" for o, n in tracker.SLUGS.items() for sec in ("families", "backtested"))
        # Short profile links (bio links), tagged for analytics
        + "".join(f"/{k} /?utm_source={v}&utm_medium=social&utm_campaign=profile 302\n" for k, v in
                  (("yt", "youtube"), ("ig", "instagram"), ("tt", "tiktok"), ("x", "x"), ("th", "threads"), ("tv", "tradingview")))
        # Short links to the free pass page, one per place the link is shown
        + "".join(f"/desk/{k} /desk/?utm_source={v}&utm_medium={m}&utm_campaign=pass 302\n" for k, v, m in
                  (("yt", "youtube", "video"), ("live", "youtube", "live"), ("ig", "instagram", "social"), ("tt", "tiktok", "social"), ("tv", "tradingview", "signature"), ("x", "x", "social"))))
    fam_new = lambda sl: f"/research/backtested/{sl}/" if research.has_results(sl) else research.family_url(sl)
    stubs = [("graveyard/", "/research/backtested/")] + [("graveyard/" + f["slug"] + "/", fam_new(f["slug"])) for f in research.FAMILIES]
    # Families without results moved from Backtested to Research
    stubs += [("backtested/" + f["slug"] + "/", research.family_url(f["slug"])) for f in research.FAMILIES if not research.has_results(f["slug"])]
    stubs.append(("lessons/", "/research/"))
    stubs += [(f"{sec}/{o}/", f"/research/{sec}/{n}/") for o, n in tracker.SLUGS.items() for sec in ("families", "backtested")]
    stubs += [(f"graveyard/{o}/", f"/research/backtested/{n}/") for o, n in tracker.SLUGS.items()]
    for old_sub, new in stubs:
        d = os.path.join(ROOT, "research", old_sub)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(
            f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{SITE}{new}">'
            f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={new}"><a href="{new}">This page has moved.</a>\n')
    json.dump([{"file": og_slug(p) + ".jpg", "h": c[0], "g": c[1], "e": c[2], "f": c[3]} for p, c in og_cards().items()],
              open(os.path.join(ROOT, "_src", "og", "cards.json"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    open(os.path.join(ROOT, "assets", "favicon.svg"), "w").write(
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><defs><radialGradient id='m' cx='.38' cy='.36' r='.7'>"
        "<stop offset='0' stop-color='#f1dcae'/><stop offset='.55' stop-color='#c8a15c'/><stop offset='1' stop-color='#8a6a32'/></radialGradient></defs>"
        "<rect width='64' height='64' rx='12' fill='#0b0d10'/><circle cx='32' cy='32' r='18' fill='url(#m)'/>"
        "<circle cx='38' cy='37' r='3' fill='#6e5226' opacity='.35'/><circle cx='27' cy='40' r='2' fill='#6e5226' opacity='.28'/><circle cx='39' cy='25' r='1.8' fill='#6e5226' opacity='.25'/></svg>\n")


if __name__ == "__main__":
    built = [
        home(), tools_index(), guides_index(),
        article("/guides/trailing-drawdown/", "Trailing drawdown, explained with numbers", GUIDES[0][2], GUIDES[0][3], ARTICLE_DD, "/tools/sizing/", "Contract Sizing tool"),
        article("/guides/prop-evaluation-math/", "The math of passing a prop evaluation", GUIDES[1][2], GUIDES[1][3], ARTICLE_MATH, "/tools/pass/", "Prop Pass Simulator"),
        article("/guides/contract-sizing/", "Sizing contracts against a trailing max loss", GUIDES[2][2], GUIDES[2][3], ARTICLE_SIZE, "/tools/sizing/", "Contract Sizing tool"),
        article("/guides/opening-range-breakout/", GUIDES[3][1], GUIDES[3][2], GUIDES[3][3], ARTICLE_ORB, "/tools/sizing/", "Contract Sizing tool",
                cta='The range height is your risk. The <a href="/tools/sizing/">Contract Sizing tool</a> turns a stop in points into a contract size your cushion can carry.'),
        article("/guides/initial-balance/", GUIDES[4][1], GUIDES[4][2], GUIDES[4][3], ARTICLE_IB, "/tools/sizing/", "Contract Sizing tool",
                cta='A wide IB means a wide stop. The <a href="/tools/sizing/">Contract Sizing tool</a> shows how many contracts that stop allows under your max loss.'),
        pine(), desk(), about(), about_videos(), indicators(), clock(), legal_disclaimer(), legal_privacy(), faq(),
    ] + research.build_all(page, ICONS) + studies.build_all(page)
    not_found()
    statics(built)
    print("built", len(built), "pages")
