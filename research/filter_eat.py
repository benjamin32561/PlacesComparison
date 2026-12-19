"""Filter an eating-out patch folder before applying (the owner, 2026-12-18: actual prices at actual places, no delivery apps).

    python filter_eat.py TASK      -> patches/TASK_f/, with a report; then apply_agent.py TASK_f --corrections

Keeps a cell when it rests on two or more venues, or when the cell it replaces is a delivery-app price or a gap (one real
venue beats a marked-up delivery menu). Drops a cell whose own sources include a third-party delivery platform, and a
single-venue cell that would replace another venue reading.
"""
import glob
import json
import os
import re
import shutil
import sys

from paths import HERE as SP
from paths import ROOT
DELIV = re.compile(r"ubereats|doordash|grubhub|postmates|seamless|just-eat|justeat|deliveroo|wolt\.com|glovo|foodora|bolt\.eu|"
                   r"lieferando|thuisbezorgd|takeaway\.com|10bis|skipthedishes|menulog|delivery_app|delivery app", re.I)
THIRD = re.compile(r"ubereats|doordash|grubhub|postmates|seamless|just-eat|justeat|deliveroo|wolt\.com|glovo|foodora|bolt\.eu|"
                   r"lieferando|thuisbezorgd|takeaway\.com|10bis|skipthedishes|menulog", re.I)
till = json.load(open(f"{ROOT}/data/domains/till.json", encoding="utf-8"))["places"]
task = sys.argv[1]
out = f"{SP}/patches/{task}_f"
shutil.rmtree(out, ignore_errors=True)
os.makedirs(out)
kept = dropped = 0
for f in sorted(glob.glob(f"{SP}/patches/{task}/*.json")):
    d = json.load(open(f, encoding="utf-8"))
    pid = d["place"]
    cells = []
    for ch in d.get("cells", []):
        c = ch.get("cell") or {}
        sku = ch["path"].split(".")[-1]
        old = (till.get(pid, {}).get("skus", {}).get(sku) or {})
        old_text = " ".join(str(old.get(k) or "") for k in ("url", "source", "product", "price_kind", "note"))
        own = " ".join(str(u or "") for u in [c.get("source"), c.get("url")] + [v.get("url") for v in c.get("venues") or []])
        n = len(c.get("venues") or [])
        if c.get("value") is None or THIRD.search(own):
            why = "no value" if c.get("value") is None else "a delivery platform among its sources"
        elif n >= 2 or sku == "big_mac" or old.get("value") is None or DELIV.search(old_text):
            cells.append(ch)
            kept += 1
            continue
        else:
            why = "one venue replacing another venue reading"
        dropped += 1
        print(f"  drop {pid} {sku}: {why}")
    if cells:
        json.dump({"place": pid, "cells": cells}, open(f"{out}/{pid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{task}: kept {kept}, dropped {dropped}")
