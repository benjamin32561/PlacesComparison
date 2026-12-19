"""Apply agent patches from patches/{TASK}/*.json through fill_cells.  usage: apply_agent.py TASK [--dry] [--only pid,pid] [--corrections]

- never overwrites a cell that already has a value (skips it and says so), unless --corrections is given and the patch
  cell carries "_why" (the stated reason; fill_cells logs it as "corrects")
- converts "needs_fx" cells: local amount (local_value / annual_<cur> / value) ÷ the policy rate for its currency
"""
import glob
import json
import re
import sys

from lib import DATE, NEW, current, fill
from paths import HERE as SPD

args = sys.argv[1:]
DRY = "--dry" in args
CORR = "--corrections" in args
ONLY = None
if "--only" in args:
    i = args.index("--only")
    ONLY = set(args[i + 1].split(","))
    args = args[:i] + args[i + 2:]
TASK = [a for a in args if not a.startswith("--")][0]


def local_of(c):
    cur = c.get("currency")
    for k, v in c.items():
        m = re.fullmatch(r"(?:annual|public_annual|other_annual)_([a-z]{3})", k)
        if m and isinstance(v, (int, float)):
            return float(v), (cur or m.group(1).upper())
    if isinstance(c.get("local_value"), (int, float)):
        return float(c["local_value"]), cur
    return float(c["value"]), cur


def convert(c):
    local, cur = local_of(c)
    if not cur or cur == "USD":
        c.pop("needs_fx", None)
        return c
    rate = NEW[cur]
    usd = round(local / rate, 2)
    c["value"] = usd
    c.setdefault("local_value", local)
    c["currency"] = cur
    c[f"fx_{cur.lower()}_per_usd"] = rate
    c["fx_date"] = DATE
    c["fx_source"] = "PlacesComparison/data/fx/policy.json"
    c.pop("needs_fx", None)
    s = f" {cur} {local:,.2f} ÷ {rate} {cur} per USD (official, {DATE}) = ${usd:,.2f}."
    key = "note" if "note" in c or "citation" not in c else "citation"
    c[key] = (c.get(key) or "").rstrip() + s
    return c


files = sorted(glob.glob(f"{SPD}/patches/{TASK}/*.json"))
for fp in files:
    patch = json.load(open(fp, encoding="utf-8"))
    pid = patch["place"]
    if ONLY and pid not in ONLY:
        continue
    cells = []
    for ch in patch["cells"]:
        if "scalar" in ch:  # plain (non-cell) field, e.g. climate.station or healthcare.other_kind
            cells.append(ch)
            continue
        cur_cell = current(ch["domain"], pid, ch["path"])
        if cur_cell.get("value") is not None and not (CORR and ch.get("_why")):
            print(f"{pid} {ch['domain']}.{ch['path']}: already has a value ({cur_cell.get('value')!r}); skipped")
            continue
        c = dict(ch["cell"])
        if c.get("needs_fx") and c.get("value") is not None:
            c = convert(c)
        cells.append({"domain": ch["domain"], "path": ch["path"], "cell": c, **({"_why": ch["_why"]} if CORR and ch.get("_why") else {})})
    bad = [c for c in cells if "cell" in c and ((c["cell"].get("value") is not None and not c["cell"].get("source"))
           or (c["cell"].get("value") is None and not c["cell"].get("gap")))]
    if bad:
        print(pid, "REJECTED (value without source or null without gap):", [b["path"] for b in bad])
        continue
    if cells:
        fill(pid, cells, f"agent-{TASK}", dry=DRY)
