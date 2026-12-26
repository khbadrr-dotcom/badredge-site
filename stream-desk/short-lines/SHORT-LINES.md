# 5-minute short voice lines test (approved by Khaled 24 Dec 2026)

Studio doc: projects/live-voice-5min-test-20261229. Thread: "Test live voice updates every 5 minutes".

## What
- Test day: **Tue 29 Dec**, both broadcasts (Tokyo 03:00-05:00, London to New York 10:30-21:00 Riyadh). Baseline: Mon 28 (and Wed 30 / Thu 31 if those desks are booked).
- Short line (15-20 s, clone voice olzFwA1WDskFsHFnKrst, eleven_v4, stability 0.4, similarity 1.0) at :05 :10 :20 :25 :35 :40 :50 :55 for the market on screen. None after the last full update (20:45 / 04:45).
- 15-minute updates unchanged (Khaled likes the voice and commentary).
- **No chime/beep before ANY voice, on every desk from Mon 28** (Khaled 24 Dec). The 2-note chime was added on the Mac by RC on 18 Dec (HANDOFF.md line "2-note chime before each update"): find it in update-watcher.py / OBS (media source or overlay audio) and remove it. Keep the T-60 s heads-up pill (visual only) unless it plays sound.
- Music unchanged (Khaled has not decided).

## Code
- `short_lines.py` (this folder): `--selftest`, `--dry-run`, `--make HHMM --schedule merged|tokyo --out DIR` (needs ELEVENLABS_API_KEY in env on the Mac; Khaled's OK is per day).
- Uses chat_commands.py Prices (Binance XAUUSDT + cal, Hyperliquid xyz:XYZ100 + cal, levels.json on the desk branch). Skips the slot if the last bar is older than 15 min.

## Mac build (Sat 26 Dec, off air, AFTER the Fri 25 runner change; read handovers/merge-install-dec25.md first)
1. Back up update-watcher.py, desk-runner.py, OBS scene collection BadrEdgeDesk.
2. Remove the chime. Test one 15-min clip in OBS preview: voice starts with no tone.
3. Add short-line playback: a runner step at each short slot minus 60 s runs `short_lines.py --make HHMM`, then plays the mp3 through the same "Gold brief" media source and duck chain as the 15-min updates, at the slot time, only if program scene matches the market and no 15-min clip is playing. Never overwrite update.json (the 15-min channel). Gate on a file `~/Documents/BadrEdgeStream/SHORT_LINES_ON` so the test runs only on Tue 29 (runner creates/removes it by date).
4. Dry run Sat: make 3 lines with the real key (Khaled's yes for that day), play in preview, check length < 20 s and no tone.
5. Log character counts per line to `~/Documents/BadrEdgeStream/short-lines/usage.log`.

## Judge
Average view duration and average concurrent viewers per broadcast (Studio, after processing): Tue 29 vs Mon 28 (and other desk days that week). Then bring Khaled the monthly ElevenLabs cost before making it permanent: ~98 lines x ~240 chars = ~24K chars per desk day; with the 15-min updates the Pro plan (650K/month) would not cover every desk day.
