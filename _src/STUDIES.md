# Research studies: how the pages work

A study page such as `/research/profitable-backtests/` is built from three sources. Nothing on it is typed in twice.

| What | Where |
|---|---|
| Words, funnel stages, file names, candidates | `_src/study_backtests.py` |
| One row per tested variant | `_src/data/profitable-backtests/variants.json` |
| Forward-test results | `research/profitable-backtests/data/forward.json` |
| Page code | `_src/studies.py`, `assets/study.js`, `assets/study.css` |
| Downloads | `research/profitable-backtests/files/` |

## Build and check

    python3 _src/build.py && python3 _src/tool_bar.py
    python3 -m http.server 8175 &
    node _src/check/study_check.js http://localhost:8175        # add "preview" to test the form
    python3 _src/check/forward_test.py

`SIGNUP_ENDPOINT` empty shows an email link, `preview` shows the form without saving, a URL connects it. `STUDY_EVENTS=1` turns on the anonymous click counts. Keep both off until the privacy page covers them.

## Six-month and twelve-month updates

1. After the cut-off (23 June 2027, 23 December 2027), replay the 37 variants (23 that qualify and 14 for comparison) with unchanged rules, settings and costs on data up to that day.
2. Have someone else, or a second program, recalculate each row from its trade list. Note the SHA-256 of each trade list.
3. Fill in `forward-results-template.csv`, one row per variant. Leave nothing empty.
4. `python3 _src/update_forward.py research/profitable-backtests results.csv` checks it. Add `--write` to save.
5. Update the status of the 23 by the rule on the page (still qualifies, no longer qualifies, undecided). A variant still undecided after twelve months gets one last review on data to 23 June 2028.
6. Build, run the checks, look at the page, and open a pull request. The author approves before it goes live.

Every save creates a new file in `data/snapshots/` and a line in `updates` inside `forward.json`, with the SHA-256 of both. Old snapshots are never changed. A correction needs a reason and is shown on the page. The page is never connected to a broker or a trading account.

## Add a study

1. Copy `study_backtests.py`, give it a new `id`, `path`, texts and file names.
2. Put its `variants.json` in `_src/data/<folder>/` with the same column names, and its `forward.json` in `<path>/data/`. A study without a forward test needs the tracker section taken out in `study_page()`.
3. Add the pair to the study list in `studies.py`, put the PDFs and the dataset in `<path>/files/`, and build.

Keep the variant IDs forever. Never reuse the ID of a removed variant.

## Rules for the content

- 13 of 54 and 13 of 325 always appear with their base. Only 54 variants went through the robustness tests.
- The 23 that passed on the earlier years always appear with the note that 19 had been developed or chosen with those years in view.
- No variant is recommended.
- Entry rules, settings, code and raw market data are never published.
- A DOI, SSRN number or index is mentioned only once it exists.

## Second study: What Survives a Wider Search?

`/research/wider-search/` is built by `_src/study_wider.py` (content and layout) and `wider_page()` in `studies.py`. It has no dataset and no live tracker: the paper PDF in `research/wider-search/files/` is the record, and the numbers on the page are copied from it. The first forward-test review is after 23 June 2027. The home page and the research index show this study as the newest; the research index also keeps the first study's card.
