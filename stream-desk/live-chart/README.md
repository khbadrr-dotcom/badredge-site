# Desk live chart (`chart.html`)

One self-contained page for an OBS browser source: 5-minute candles for one market per view, with the desk's labelled key levels. No account, no login, no cookies, no TradingView session. The chart library (TradingView Lightweight Charts 4.2.3, Apache-2.0) is inlined, so the page needs the network only for prices and the levels file.

Written 21 Dec 2026, 00:25–00:50 UTC. **Not yet run against the real price hosts** (they are blocked in the build container). Read "What is verified" before putting it on air.

## 1. Source chosen, and why

| Market | Feed (no key, public) | Why |
|---|---|---|
| Gold `?m=gold` | Binance USDⓈ-M perpetual `XAUUSDT`: REST `fapi.binance.com/fapi/v1/klines` + stream `wss://fstream.binance.com/market/ws/xauusdt@kline_5m` | Trades 24/7, deep, moves tick for tick with OANDA gold at a near-constant premium |
| Nasdaq `?m=nas` | Hyperliquid perpetual `xyz:XYZ100` (Nasdaq-100 perp): `POST api.hyperliquid.xyz/info` (`candleSnapshot`) + `wss://api.hyperliquid.xyz/ws` | The only no-key, browser-reachable, 24/7 Nasdaq-100 price found. Looser match than gold (see accuracy) |

Neither feed is OANDA. Each sits a steady distance from OANDA, so the page **adds an offset** ("calibration") to the feed price so that candles, the price tag and the key levels all read in OANDA terms. The caption at the bottom of the picture says which feed is shown and the offset in use.

Rejected:

- **Pyth Hermes / Benchmarks.** Hermes has required an API key since 26 Aug 2026 (an unauthenticated price request returned 401 tonight), and the Benchmarks TradingView-shim history URL returned 404. Pyth also lists `Equity.Index.US100/USD`, but it is behind the same key.
- **Logged-out TradingView pages or TradingView's private data socket.** That is what froze tonight, and using their socket outside their widget is against their terms.
- **TradingView embed widget.** Live and exact OANDA data, but it cannot draw our lines. Keep it as the standby scene.
- **OANDA public endpoints.** There are none without a token. With a free OANDA *practice* account token the data would be exact OANDA for both markets. An adapter is included (`?src=oanda&tok=...`) but is completely untested, and the account is Khaled's to create. This is the route to an exact Nasdaq.
- **Binance for Nasdaq.** Binance has only a QQQ (ETF) perpetual, not a Nasdaq-100 one. Scaling an ETF price to index points is not accurate enough for labelled levels.

## 2. Accuracy against OANDA (measured, 5-minute closes, same bars)

Data read through the TradingView data connector at 00:20–00:35 UTC on 21 Dec.

**Gold, Binance XAUUSDT perp minus OANDA XAUUSD**

| Window | Bars compared | Difference | Mean |
|---|---|---|---|
| Sun 20 Dec 23:00 – Mon 00:25 UTC (reopen) | 17 | +5.18 to +5.95 | +5.6 |
| Fri 18 Dec 13:45 – 22:00 UTC (US session) | 17 (sampled) | +5.73 to +6.44 | +6.1 |

With the offset applied the chart is within about **±0.4 USD** of OANDA inside a session (0.01 %). The premium moved about 0.5 USD between Friday and Sunday, so recalibrate before each desk.

**Nasdaq, OANDA NAS100USD minus Hyperliquid XYZ100**

| Window | Bars compared | Difference | Mean |
|---|---|---|---|
| Sun 20 Dec 23:00 – Mon 00:25 UTC | 17 | +33.9 to +43.7 | +38 |
| Fri 18 Dec 14:30 – 22:00 UTC (US session, index +2 %) | 31 (every 3rd bar) | +7.8 to +38.0 | about +28 |

On Friday the gap widened from about +8–20 points in the first hour to +25–38 later. So even after calibration Nasdaq can sit **15–30 points** (0.05–0.1 %) away from OANDA within one US session; in a quiet hour it holds within about ±5. Candle shapes match; exact touches of a level do not. Typical Nasdaq day range is 488 points, so the picture is right, but **commentary must take the Nasdaq price from OANDA (the connector), not from the screen**, and should not call a touch of a level from this chart alone.

**Recommendation.** Gold: use this page. Nasdaq: use this page only if the desk recalibrates at go-live and about every 30 minutes; otherwise stay on the TradingView widget scene (exact price, no lines). For an exact Nasdaq with lines, the OANDA practice-token route is the fix.

Two more things to know: perpetuals trade through the weekend, so the first hours after a Sunday reopen show flat weekend candles to the left; and the samples above are two sessions, not a long history.

## 3. Loading it in OBS

Copy `chart.html` to the Mac (any folder). In the browser source **leave "Local file" unticked** (a query string is needed) and paste a URL:

```
file:///Users/<name>/<folder>/chart.html?m=gold
file:///Users/<name>/<folder>/chart.html?m=nas
```

Width 1920, height 1080 (it fills whatever size the source has). Suggested source settings: "Shutdown source when not visible" off, "Refresh browser when scene becomes active" off. The page heals itself; a refresh only costs a one-second backfill.

Parameters (all optional):

| Param | Default | Meaning |
|---|---|---|
| `m` | `gold` | `gold` or `nas` |
| `off` | from levels file | Offset added to the feed price, e.g. `off=-5.6`. Overrides the file |
| `levels` | GitHub raw URL below | URL of a levels JSON |
| `levelsjson` | – | The JSON itself, URL-encoded |
| `nolevels=1` | – | Draw no lines |
| `bars` | `68` | Candles on screen (68 = 5 h 40 min) |
| `gap` | `13` | Empty candle slots right of the last candle |
| `candles=white` | teal/rose | White up, grey down |
| `tz` | `3` | Hours from UTC for the time axis |
| `fit=0` | on | Stop the scale from reaching out to levels just outside the candles |
| `debug=1` | off | Status box top right (never on air) |
| `src`, `sym` | per market | Force a feed: `src=binance|hl|oanda`, `sym=` its symbol |
| `tok` | – | OANDA practice token, only with `src=oanda` (keep the URL private) |
| `binrest`, `binws`, `hlrest`, `hlws`, `oanda` | official hosts | Endpoint overrides |

### Levels file

Default URL: `https://raw.githubusercontent.com/khbadrr-dotcom/badredge-site/claude/project-thread-0j01j6/stream-desk/levels.json` (**404 at 00:23 UTC, the file is not published yet**). Re-read every 60 s; GitHub's CDN can hold an old copy for about 5 minutes.

Same shape as `levels/levels-2026-12-21.json`, plus two optional keys:

```json
{
  "date": "2026-12-21",
  "gold": { "yday_high": 3712.65, "yday_low": 3627.76, "prev_low": 3653.02, "monthly_open": 3628.69,
            "daily_open": 3662.58, "weekly_open": 3662.58,
            "week_high_last": 3747.66, "week_low_last": 3613.65, "week_mid_last": 3680.65 },
  "nas":  { "...": "same keys" },
  "cal":  { "gold": { "binance": -5.6 }, "nas": { "hl": 38 } },
  "labels": { "gold": { "prev_low": "Previous day low" } }
}
```

- `cal` = OANDA price minus feed price. A plain number per market also works (`"cal": {"gold": -5.6}`).
- Styles: gold `#D9B46C` lines; monthly open teal `#4FB8A0`; last week high/low width 3; `prev_low` dashed; last week 50 % dotted. Equal prices merge into one line ("Daily + weekly open", "Yesterday + last week high"). Two lines closer than a label height get their labels on opposite sides.
- `prev_low` is labelled "Previous day low". If it means something else, set it under `labels`.
- If the file cannot be loaded, the embedded 21 Dec values (and the embedded offsets −5.6 / +38) are used, **only until 22:00 UTC on 21 Dec**. After that the page draws no lines and applies no offset rather than showing old ones. A file that loaded once is kept if a later reload fails.

### How to calibrate (before each desk, and about every 30 min for Nasdaq)

Take the last three **closed** 5-minute bars from the connector for `OANDA:XAUUSD` and `BINANCE:XAUUSDT.P`, and for `OANDA:NAS100USD` and `HIP3XYZ:XYZ100USDC.P`. `cal` = median of (OANDA close − feed close). Publish it in `levels.json`, or pass `off=`.

## 4. What the page does when things go wrong

| Situation | Behaviour |
|---|---|
| Stream drops or is silent 5 s | Polls the REST candles every 2.5 s, reconnects the stream with back-off (1 → 15 s) |
| Binance stream path `/market/ws/` refused | Tries the legacy `/ws/` path next, polling meanwhile |
| Any time | Full 300-bar resync every 60 s |
| No price change for 90 s | `console.warn("[live-chart gold] STALE: ...")` every 30 s, reconnect + resync. On screen only the small LIVE badge fades out; no message |
| Gold feed unreachable (4 failures) | Switches to Hyperliquid `xyz:GOLD` with offset 0; caption says "not aligned to OANDA" |
| Nasdaq feed unreachable | No second feed: the chart stays empty or stops moving. Switch to the widget scene |
| Market closed (weekend) | Perpetuals keep trading, so candles keep printing; they are not OANDA's session |
| Offset out of date | Lines and candles disagree by the drift. Nothing detects this except the pre-desk check |

`window.__chartStatus` holds `lastPrice`, `feedPrice`, `offset`, `mode` (`stream`/`polling`), `tickAgeMs`, `fresh`, `staleWarns`, `levels` for automated checks.

## 5. Pre-desk check (every desk, before go-live)

1. Open each URL with `&debug=1` in Chrome on the Mac. Expect `bars: 300`, `mode: stream` (or `polling`), `fresh: true`, `tickAgeMs` under a few thousand.
2. Take two OBS screenshots of each chart source **60 s apart**. They must differ (last candle and the price in the header).
3. Read OANDA from the connector. The header price must match: gold within 1 USD, Nasdaq within 10 points. If not, recalibrate (section 3) and repeat.
4. Check the caption shows today's levels date and the lines sit at the prices on the cards.
5. If step 2 or 3 fails twice, use the TradingView widget scene for that market.

## 6. What is verified, and what is not

Verified in the build container (Playwright 1.63, Chromium, 1920×1080, page opened from `file://`, exchange endpoints mocked with recorded bars re-timed to now): all 20 checks in `test/test-results.json` pass. Backfill on load; screenshots 60 s apart differ; shown price = feed + offset; stream loss → polling; 95 s freeze → console warning, nothing alarming on screen, self-recovery; levels and offset from the GitHub URL, from `?levels=`, `?off=`; out-of-date embedded levels dropped; gold failover.

Screenshots (mock feed, real recorded bars): `test-gold-1.png`, `test-gold-2.png`, `test-nas-1.png`, `test-nas-2.png`, `test-nas-stalled.png`, `test-gold-polling-debug.png`, `test-gold-levels-from-github.png`, `test-gold-old-embedded-levels-dropped.png`, `test-gold-white-candles.png`.

Sample data: `test/sample.json` holds 96 recorded 5-minute bars each of Binance XAUUSDT perp and XYZ100 (20 Dec 16:30 – 21 Dec 00:25 UTC). Highs, lows and closes are as recorded; the harness uses the previous close as each open, and walks the last bar with a seeded random step to simulate live ticks.

**Not verified (blocked here: `fapi.binance.com`, `fstream.binance.com`, `api.hyperliquid.xyz`, `hermes.pyth.network`, `benchmarks.pyth.network`, `unpkg.com`, `cdn.jsdelivr.net`). Check on the Mac:**

1. Binance REST from a browser page: the endpoint answered with real bars at 00:27 UTC through an outside fetch service, but its CORS header for a `file://` page was not seen.
2. Binance stream on `/market/ws/` (path taken from Binance's April 2026 change notice).
3. Hyperliquid: the coin name `xyz:XYZ100` for `candleSnapshot` and the `candle` / `l2Book` subscriptions was never called. It is inferred from the TradingView symbol `HIP3XYZ:XYZ100USDC.P` and third-party client docs. If it is wrong, Nasdaq shows no candles; `&sym=` overrides it.
4. `xyz:GOLD` (gold failover name) is a guess.
5. Whether both hosts are reachable from the Mac's network.
6. Rendering inside OBS's browser source itself.
7. The OANDA adapter, end to end.

Quick reachability test from the Mac's Terminal:

```
curl -s 'https://fapi.binance.com/fapi/v1/klines?symbol=XAUUSDT&interval=5m&limit=2'
NOW=$(($(date +%s)*1000)); curl -s -X POST https://api.hyperliquid.xyz/info -H 'Content-Type: application/json' \
  -d "{\"type\":\"candleSnapshot\",\"req\":{\"coin\":\"xyz:XYZ100\",\"interval\":\"5m\",\"startTime\":$((NOW-900000)),\"endTime\":$NOW}}"
```

Both should print candle rows.

## 7. Files

- `chart.html`: the page (195 KB, library inlined).
- `README.md`: this file.
- `test-*.png`: test screenshots.
- `test/test.js`, `test/sample.json`, `test/test-results.json`: the checks. Run `node test/test.js` where Playwright is installed (about 2 minutes).
