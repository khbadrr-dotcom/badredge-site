"""Tests update_forward.py in a temporary folder with made-up numbers. It never touches the published data."""
import csv, io, json, os, shutil, sys, tempfile, contextlib
from datetime import date
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); sys.dont_write_bytecode = True
import update_forward as u
SRC = os.path.join(H, "../../research/profitable-backtests/data/forward.json")
T = tempfile.mkdtemp(); os.makedirs(T + "/data"); shutil.copy(SRC, T + "/data/forward.json")
fw = json.load(open(T + "/data/forward.json")); fw.update(updates=[], latest_verified=None)
for c in fw["candidates"]: c.update(results=[], status="Running")
json.dump(fw, open(T + "/data/forward.json", "w")); before = open(T + "/data/forward.json").read()
good = lambda cut="2027-06-23", v="2027-07-01": [dict(zip(u.COLS, [c["id"], cut, "50", "100", "54.0", "1.2", "80", v, "Test", "a" * 64, ""])) for c in fw["candidates"]]
def run(rows, day=date(2027, 7, 2), **k):
    p = T + "/in.csv"
    with open(p, "w", newline="") as f: w = csv.DictWriter(f, u.COLS); w.writeheader(); w.writerows(rows)
    b = io.StringIO()
    with contextlib.redirect_stdout(b): r = u.main(T, p, today=day, **k)
    return r, b.getvalue()
def edit(i, **k): r = good(); r[i].update(k); return r
n = 0
def ok(name, cond):
    global n; assert cond, name; n += 1; print("ok ", name)
for name, rows in [("missing candidate", good()[1:]), ("duplicate", good() + good()[:1]), ("unknown ID", edit(0, variant_id="BE-001")), ("empty value", edit(0, net_usd="")), ("text value", edit(0, completed_trades="n/a")), ("wrong cut-off", edit(0, cutoff="2027-05-01")),
                   ("impossible win rate", edit(0, win_rate_pct="55.5")), ("profit factor against net", edit(0, profit_factor="0.8")), ("drawdown below the loss", edit(0, net_usd="-500", profit_factor="0.8")), ("no source hash", edit(0, source_sha256="x")), ("verified before the cut-off", edit(0, verified_on="2027-06-01")), ("nobody verified", edit(0, verified_by=""))]:
    ok("stops: " + name, run(rows, write=True)[0] == 1 and open(T + "/data/forward.json").read() == before and not os.path.exists(T + "/data/snapshots"))
ok("stops: cut-off in the future", run(good(), date(2027, 1, 5), write=True)[0] == 1)
ok("check only writes nothing", run(good())[0] == 0 and open(T + "/data/forward.json").read() == before)
ok("saves snapshot and log", run(good(), write=True)[0] == 0 and os.path.exists(T + "/data/snapshots/2027-06-23.json"))
s1 = open(T + "/data/snapshots/2027-06-23.json").read()
ok("refuses to overwrite", run(good(), write=True)[0] == 1)
ok("correction keeps the first snapshot", run(edit(0, net_usd="90"), write=True, correct="wrong fee")[0] == 0 and open(T + "/data/snapshots/2027-06-23.json").read() == s1 and os.path.exists(T + "/data/snapshots/2027-06-23-r2.json"))
ok("second cut-off keeps the first and completes the test", run(good("2027-12-23", "2028-01-03"), date(2028, 1, 4), write=True)[0] == 0)
f = json.load(open(T + "/data/forward.json")); ok("two results each, three log lines", all(len(c["results"]) == 2 and c["status"] == "Completed" for c in f["candidates"]) and len(f["updates"]) == 3 and f["latest_verified"] == "2028-01-03")
if "--keep" in sys.argv: print(T)
else: shutil.rmtree(T)
print(n, "tests passed")
