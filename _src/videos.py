"""Badr Edge YouTube videos shown on the site (watch-hours plan step 3, 24 Dec 2026).

Each guide and indicator gets the one public video that covers the same idea. Nothing plays until the
visitor presses play: the page shows a still from YouTube, and the player loads only after the click.

Only add a video once it is public. A scheduled or private video shows "Video unavailable" in the player.
"""
import html
import json

# id: (title as on YouTube, length in seconds, published (UTC), "long" or "short")
VIDEOS = {
    "dIsV5lDywV0": ("Trailing Drawdown Explained (Prop Firm Rules): Intraday vs End of Day, 10,000 Runs", 656, "2026-12-04T17:00:24Z", "long"),
    "_b0P8GGOkz4": ("How Fast Should You Pass a Prop Firm Challenge? Slow Passes Paid Out More (20,000 Runs)", 672, "2026-12-12T17:00:09Z", "long"),
    "1kKaJ6hCiMU": ("The $50K Account That Risks $2K", 197, "2026-12-01T17:00:30Z", "long"),
    "kGo27eQB0s4": ("The First 30 Minutes of New York, Measured (Gold & Nasdaq)", 256, "2026-11-22T17:00:11Z", "long"),
    "RaqniLqTWBk": ("Opening range: does price take both sides?", 74, "2026-12-18T10:30:22Z", "short"),
    "OHAamep31Y8": ("Gold opening range breakout: what the marker shows", 48, "2026-12-17T15:00:23Z", "short"),
    "VdLFNSEMnug": ("Nasdaq Breaks Yesterday's High. How Often Is It Fake?", 629, "2026-12-03T17:00:25Z", "long"),
    "TFBhjYIHHig": ("Fair Value Gap Strategy Backtest: Every FVG for a Year (Gold & Nasdaq)", 204, "2026-11-30T17:00:36Z", "long"),
    "YsczVNU8UZQ": ("SMT Divergence Trading Strategy on Gold (XAUUSD) and Silver: 80 Signals Since 2016", 675, "2026-12-13T17:00:36Z", "long"),
    "gpCglE8Kr9Q": ("Does price come back to the POC? Value Area Desk", 74, "2026-12-18T08:00:36Z", "short"),
    "ky4Gka9LkEk": ("Parabolic SAR + 200 EMA Strategy Backtest on Gold (XAUUSD): 543 Trades, Net Loss After Costs", 644, "2026-12-22T17:00:38Z", "long"),
    "o0JAEIOdv_I": ("Best Time to Trade Gold (XAUUSD): New York or Asian Session? 255 Days Measured", 223, "2026-11-21T13:00:07Z", "long"),
    "LdvJn_gg0tc": ("Stacked buying: does it hold on the retest?", 70, "2026-12-23T11:30:38Z", "short"),
    "ZZcEG95xvj0": ("Up at halfway, up at the close? HTF Candle Map", 69, "2026-12-19T12:30:08Z", "short"),
    "n4OunK5pFoA": ("How long does a strong trend last? Trend Regime Desk", 74, "2026-12-19T10:30:13Z", "short"),
    "XCLJma637hw": ("Trend flips: how often did they run 2x? Flip Scorecard", 78, "2026-12-18T12:30:33Z", "short"),
    "BFshSZnP4Ac": ("How far does price travel in a day? Range Cone", 80, "2026-12-19T18:30:35Z", "short"),
    "ydwR3YNrewE": ("ICT Trading Strategy Backtested on Gold (XAUUSD) and Nasdaq: 1 of 24 Tests Beat Chance", 654, "2026-12-21T17:00:20Z", "long"),
    "RJw0OW_CdSo": ("Round Numbers on Gold: Do XAUUSD Round Levels Trap Traders?", 622, "2026-12-16T17:00:05Z", "long"),
    "cKw5MJj528A": ("Price stretched far: does it snap back? Kernel Bands", 73, "2026-12-18T18:30:25Z", "short"),
}

GUIDE_VIDEO = {
    "/guides/trailing-drawdown/": "dIsV5lDywV0",
    "/guides/prop-evaluation-math/": "_b0P8GGOkz4",
    "/guides/contract-sizing/": "1kKaJ6hCiMU",
    "/guides/opening-range-breakout/": "kGo27eQB0s4",
    "/guides/initial-balance/": "RaqniLqTWBk",
}

# Indicator slug -> video. Indicators left out have no public video on the same idea yet.
IND_VIDEO = {
    "session-opening-range": "OHAamep31Y8",
    "key-level-break-retest": "VdLFNSEMnug",
    "fvg-inversion-zones": "TFBhjYIHHig",
    "smt-divergence": "YsczVNU8UZQ",
    "value-area-desk": "gpCglE8Kr9Q",
    "trend-desk": "ky4Gka9LkEk",
    "first-half-hour-bias": "kGo27eQB0s4",
    "gold-hours": "o0JAEIOdv_I",
    "orb-ib-desk": "RaqniLqTWBk",
    "order-flow-footprint": "LdvJn_gg0tc",
    "htf-candle-map": "ZZcEG95xvj0",
    "trend-regime-desk": "n4OunK5pFoA",
    "flip-scorecard": "XCLJma637hw",
    "range-projection-cone": "BFshSZnP4Ac",
    "smart-money-concepts-signals": "ydwR3YNrewE",
    "round-number-levels": "RJw0OW_CdSo",
    "kernel-envelope": "cKw5MJj528A",
}

assert set(GUIDE_VIDEO.values()) | set(IND_VIDEO.values()) <= set(VIDEOS), "every linked video needs a VIDEOS row"

PLAY_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg>'


def length(vid):
    s = VIDEOS[vid][1]
    return f"{s // 60}:{s % 60:02d}"


def thumb(vid):
    return f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"


def facade(vid, label=None):
    """A still with a play button. vids.js swaps it for the YouTube player when it is pressed."""
    title, _, _, kind = VIDEOS[vid]
    t = html.escape(title)
    what = "Short" if kind == "short" else "Video"
    label = label or f"Watch the {what.lower() if kind == 'long' else what}"
    return f"""<figure class="vid" data-kind="{kind}">
  <button type="button" class="vid-btn" data-yt="{vid}" data-kind="{kind}" data-title="{t}" aria-label="Play the video: {t}">
    <img src="{thumb(vid)}" alt="" width="480" height="360" loading="lazy" decoding="async">
    <span class="vid-play">{PLAY_SVG}</span>
  </button>
  <figcaption><span class="eyebrow">{label}</span><b>{t}</b><small>{what} · {length(vid)} · YouTube</small></figcaption>
</figure>"""


def card_button(vid):
    """The 'Watch' row under an indicator card. It opens the same player in a dialog."""
    title, _, _, kind = VIDEOS[vid]
    t = html.escape(title)
    what = "Watch the Short" if kind == "short" else "Watch the video"
    return (f'<button type="button" class="ind-watch vid-btn" data-yt="{vid}" data-kind="{kind}" data-title="{t}" '
            f'aria-label="{what}: {t}">{PLAY_SVG}<span>{what}</span><small>{length(vid)}</small></button>')


def video_object(vid, desc):
    """schema.org VideoObject for a guide's video (helps the page show as a video result in search)."""
    title, secs, published, _ = VIDEOS[vid]
    return {"@type": "VideoObject", "name": title, "description": desc,
            "thumbnailUrl": thumb(vid), "uploadDate": published, "duration": f"PT{secs // 60}M{secs % 60}S",
            "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}", "url": f"https://www.youtube.com/watch?v={vid}"}


def video_jsonld(vid, desc):
    data = json.dumps({"@context": "https://schema.org", **video_object(vid, desc)}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + data.replace("</", "<\\/") + "</script>"


# One dialog per page. Built by vids.js on first use, so pages without videos carry nothing extra.
SCRIPT = '<script src="/assets/vids.js" defer></script>'
