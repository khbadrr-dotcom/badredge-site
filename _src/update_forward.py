"""Adds one verified set of forward-test results to a study page.

  python3 _src/update_forward.py research/profitable-backtests results.csv            checks the file and shows what would change
  python3 _src/update_forward.py research/profitable-backtests results.csv --write    writes the snapshot, the log and data/forward.json

The CSV uses the columns of forward-results-template.csv, one row per candidate, one cut-off per file.
Nothing is estimated or filled in: a missing or unlikely value stops the whole file.
A saved snapshot is never overwritten. To correct a published result, run it again with
  --correct "what was wrong"
which saves a second snapshot (<cut-off>-r2.json) and keeps the first one in place.
Then run python3 _src/build.py. See STUDIES.md.
"""
import csv, hashlib, json, os, re, sys
from datetime import date, datetime, timezone

COLS = ["variant_id", "cutoff", "completed_trades", "net_usd", "win_rate_pct", "profit_factor", "max_drawdown_usd", "verified_on", "verified_by", "source_sha256", "note"]


def check(rows, fw, today):
    err, out = [], {}
    ids = [c["id"] for c in fw["candidates"]]
    got = [r["variant_id"].strip() for r in rows]
    for i in ids:
        if got.count(i) != 1: err.append(f"{i}: {got.count(i)} rows, needs exactly 1")
    err += [f"{i}: not a candidate of this study" for i in got if i not in ids]
    cuts = {r["cutoff"].strip() for r in rows}
    if len(cuts) != 1 or not cuts <= {c["date"] for c in fw["cutoffs"]}: err.append(f"cutoff must be one of {[c['date'] for c in fw['cutoffs']]}, found {sorted(cuts)}")
    cut = sorted(cuts)[0] if cuts else ""
    if cut > today.isoformat(): err.append(f"cutoff {cut} is still in the future")
    for r in rows:
        i = r["variant_id"].strip(); bad = lambda m: err.append(f"{i}: {m}")
        def num(k, f=float):
            try: return f(r[k].strip())
            except ValueError: bad(f"{k} is missing or not a number: {r[k]!r}")
        n, net, dd = num("completed_trades", int), num("net_usd"), num("max_drawdown_usd")
        if n is None or net is None or dd is None: continue
        if n < 0 or dd < 0: bad("trades and drawdown cannot be negative")
        win = pf = None
        if n == 0:
            if net or dd: bad("no trades, but a result other than 0")
        else:
            win = num("win_rate_pct")
            if win is not None and not 0 <= win <= 100: bad("win rate must be 0 to 100")
            if win is not None and abs(win * n / 100 - round(win * n / 100)) > max(.02, n * .0006): bad(f"a win rate of {win}% is not possible with {n} trades")
            if win == 100 and not r["profit_factor"].strip(): pf = None
            else:
                pf = num("profit_factor")
                if pf is not None and (pf < 0 or (net > 0) != (pf > 1) and abs(pf - 1) > .005): bad("profit factor and net profit do not agree")
            if net < 0 and dd < -net - 1: bad("drawdown is smaller than the loss")
        v = r["verified_on"].strip()
        try:
            if not cut <= date.fromisoformat(v).isoformat() <= today.isoformat(): bad("verified_on must be between the cut-off and today")
        except ValueError: bad("verified_on must be a date, YYYY-MM-DD")
        if not r["verified_by"].strip(): bad("verified_by is empty")
        if not re.fullmatch(r"[0-9a-f]{64}", r["source_sha256"].strip()): bad("source_sha256 must be the SHA-256 of the trade list behind this row")
        out[i] = {"cutoff": cut, "completed_trades": n, "net_usd": round(net), "win_rate_pct": win, "profit_factor": pf, "max_drawdown_usd": round(dd), "verified_on": v, "source_sha256": r["source_sha256"].strip(), "note": r["note"].strip()}
    return cut, out, err


def main(folder, path, write=False, correct=None, today=None):
    today = today or datetime.now(timezone.utc).date()
    data = os.path.join(folder, "data"); fj = os.path.join(data, "forward.json")
    fw = json.load(open(fj, encoding="utf-8")); raw = open(path, "rb").read()
    rd = csv.DictReader(raw.decode("utf-8-sig").splitlines()); rows = list(rd)
    if rd.fieldnames != COLS: return print("The columns must be: " + ", ".join(COLS)) or 1
    cut, res, err = check(rows, fw, today)
    sd = os.path.join(data, "snapshots"); ex = [f for f in (os.listdir(sd) if os.path.isdir(sd) else []) if f.startswith(cut) and f.endswith(".json")]
    if ex and not correct: err.append(f"results for {cut} are already saved. To correct them use --correct \"reason\"")
    if correct and not ex: err.append("there is nothing to correct yet")
    if err: print(f"STOPPED, {len(err)} problem(s), nothing written:\n  " + "\n  ".join(err)); return 1
    print(f"{cut}: {len(res)} rows are valid. In profit: {sum(r['net_usd'] > 0 for r in res.values())}. Trades: {sum(r['completed_trades'] for r in res.values())}.")
    if not write: print("Check only. Add --write to save."); return 0
    os.makedirs(sd, exist_ok=True); name = cut + (f"-r{len(ex) + 1}" if ex else "") + ".json"; now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    snap = json.dumps({"study": fw["study"], "research_version": fw["research_version"], "cutoff": cut, "saved_at": now, "input_sha256": hashlib.sha256(raw).hexdigest(), "correction": correct, "results": res}, indent=1, ensure_ascii=False)
    with open(os.path.join(sd, name), "x", encoding="utf-8") as f: f.write(snap)          # "x" refuses to overwrite
    vb = sorted({r["verified_by"].strip() for r in rows})
    fw.setdefault("updates", []).append({"cutoff": cut, "file": "snapshots/" + name, "sha256": hashlib.sha256(snap.encode()).hexdigest(), "saved_at": now, "verified_on": max(r["verified_on"] for r in res.values()), "verified_by": ", ".join(vb), "correction": correct})
    last = cut == fw["cutoffs"][-1]["date"]
    for c in fw["candidates"]:
        c["results"] = [r for r in c["results"] if r["cutoff"] != cut] + [res[c["id"]]]
        c["results"].sort(key=lambda r: r["cutoff"])
        if last: c["status"] = "Completed"
    fw["latest_verified"] = fw["updates"][-1]["verified_on"]
    tmp = fj + ".tmp"; open(tmp, "w", encoding="utf-8").write(json.dumps(fw, indent=1, ensure_ascii=False) + "\n"); os.replace(tmp, fj)
    print(f"Saved {name} and updated forward.json. Now run python3 _src/build.py"); return 0


if __name__ == "__main__":
    a = sys.argv[1:]; cor = a[a.index("--correct") + 1] if "--correct" in a and a.index("--correct") + 1 < len(a) else None
    p = [x for x in a if not x.startswith("--") and x != cor]
    if len(p) != 2 or ("--correct" in a and not cor): sys.exit(__doc__)
    sys.exit(main(p[0], p[1], "--write" in a, cor))
