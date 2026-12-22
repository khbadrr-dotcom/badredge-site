# Merged London to New York desk + chat commands (from Mon 28 Dec 2026)

Decision: Khaled, card in thread "Review live streams and grow viewers", 22 Dec 08:09 UTC, option "Yes, plus chat commands".
Built 22 Dec by thread "Merge London and NY into one live". This file wins over DAY-THREAD.md where they differ, from Mon 28 Dec.

## 1. Schedule from Mon 28 Dec (Riyadh, UTC+3)
| Broadcast | On air | Key / OBS profile | Markets on screen | Voice updates |
|---|---|---|---|---|
| Tokyo (unchanged) | 03:00-05:00 | "Tokyo desk" / main BadrEdge | gold :00/:30, Nasdaq :15/:45 | every 15 min |
| London to New York (NEW, one broadcast) | 10:30-21:00 (10.5 h, under YouTube's 12 h archive limit) | "Default stream key" / BadrEdge-London | 10:30-15:59:30 gold only ("Gold desk" scene); 15:59:30-21:00 Nasdaq :00/:30, gold :15/:45 ("NY desk Nasdaq" / "NY desk Gold") | every 15 min, 42 a day |

- The "NY desk" key and BadrEdge-NY profile are no longer used. Do not delete them (fallback).
- Voice: 10:30 opener (Tokyo recap + gold levels). 16:00 is a second opener for both markets (recap of Tokyo + London, Nasdaq levels), as the NY opener today. Last update 20:45 ends "Next desk: Tokyo open." No London-to-NY hand-off line at 13:30: the stream simply continues.
- Overlay header (state files "desk" field): "London desk" until 15:55, then "New York desk". The day thread pushes state with DESK=london before 10:22 and DESK=ny at about 15:50.
- Closing card at 20:59 names "Tokyo 03:00" (Friday: "Monday, Tokyo open").
- Mac off-air windows on desk days shrink to 05:00-10:30 and 21:00-03:00 Riyadh. Nothing on the Mac screen 10:30-21:00.

## 2. YouTube broadcasts
- Title: `🔴 GOLD LIVE: XAUUSD + Nasdaq Live Chart | London to New York Session Key Levels | <d> Dec 2026`
- Description: London 18 Dec text with "gold (XAUUSD) and Nasdaq 100 charts, London open through the New York session" and "Type !gold, !nas or !levels in the chat and the answer shows on screen."
- Category Education, playlist "Live Market Desk", key "Default stream key", auto-start + auto-stop ON the evening before (after the previous one ended). Create UNLISTED; the visibility rule makes the next desk day's broadcasts Public each evening after the desk.
- Thumbnail: `thumbs/make_thumb_v7_lny.py xau 0 out.html gr "<MON 28 DEC>"` (approved v4/v5 look: GOLD big, "LONDON TO NEW YORK" in gold, LIVE + "XAUUSD + NQ" + date, Tower Bridge line art). Render in the thumbs folder (art paths are relative), 1672x941 then 1280x720. Mon/Tue files: `thumbs/week-dec28/lny-mon.jpg`, `lny-tue.jpg` (candles from 17 Dec data: refresh stream-mock data and re-render Thursday if wanted). New creative: needs Khaled's Approve in the Studio before upload; until then upload the approved London thumbnail style (make_thumb_v4/v5 xau).
- Tokyo Mon 28 / Tue 29: as this week (make_thumb_v6_tokyo.py, Tokyo desk key).

## 3. Chat commands (on screen only)
Files in this folder: `chat_commands.py` (stdlib Python 3.9+), `chat-answer.html` (OBS browser source), `selftest-levels.json`.
- Reads the public live chat of the broadcast the way YouTube's pop-out chat does (no login, no API key, no quota). Never posts to YouTube. Viewer text is never shown, only the command and a cleaned viewer name (ASCII, 18 chars, blocklist -> "a viewer").
- Commands: `!gold` (`!xau`), `!nas` (`!nq`, `!nasdaq`): price, distance from today's open, range so far vs typical day, nearest drawn level. `!levels` (or `!levels gold|nas`): all drawn levels with "Price now" in place. `!next`: next voice update market + minutes. `!help`.
- Prices: same feeds and calibration as the on-air lines chart (Binance XAUUSDT + cal, Hyperliquid xyz:XYZ100 + cal); levels from the same levels.json the chart reads. Answers can differ from OANDA by the chart's calibration error (gold about $0.5, Nasdaq up to 30 pts); the card never claims OANDA.
- Card: glass, gold hairline, 12 s, bottom-left over the chart, timer bar; always-on pill "Type in chat !gold !nas !levels". One command per viewer per minute, same command within 20 s merges ("and 2 more"), queue max 4.
- Run: `python3 chat_commands.py --video <broadcastId> --schedule merged --log ~/Documents/BadrEdgeStream/chat-commands.log` (Tokyo: `--schedule tokyo`). Overlay URL `http://127.0.0.1:8765/chat-answer.html`, browser source 1920x1080 on the three desk scenes, "Shutdown source when not visible" off.
- Runner hook: start at T-2 with that day's broadcast id, kill at desk end. Self test: `python3 chat_commands.py --selftest --port 8799`.

## 4. Mac install status
See section "Install log" at the bottom (filled by the thread that installs it).

## Install log
