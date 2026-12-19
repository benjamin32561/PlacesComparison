"""Shared helpers for applying research patches: read a stored cell, and write cells through ``scripts/fill_cells.py``.

``DATE`` and ``NEW`` are the locked official FX rates (``data/fx/policy.json``) used to convert a patch cell marked
``needs_fx`` from its local amount to USD.
"""
import json
import os
import subprocess
import sys

from paths import HERE, ROOT

_P = json.load(open(f"{ROOT}/data/fx/policy.json", encoding="utf-8"))
DATE = "2026-12-07"
NEW = {k: (v if isinstance(v, (int, float)) else v.get("rate", v.get("value"))) for k, v in _P["rates"].items()}
PY = [sys.executable, "-X", "utf8"]
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
APPLIED = f"{HERE}/patches/_applied"


def current(domain, pid, path):
    """The stored cell at a dotted path in a place's row of ``data/domains/<domain>.json``, or ``{}`` when absent."""
    row = json.load(open(f"{ROOT}/data/domains/{domain}.json", encoding="utf-8"))["places"][pid]
    for k in path.split("."):
        row = row.get(k, {})
    return row


def fill(pid, cells, tag, why="", dry=False):
    """Write cells as ``patches/_applied/<pid>-<tag>.json`` and run ``fill_cells.py`` on it (it runs the checker).

    A cell that replaces a stored value gets "corrects" (its own "_why", else ``why``); one that replaces a named gap
    gets "replaces": "gap". An unchanged ``*_pct`` cell is skipped. Exits 1 when fill_cells fails.
    """
    out = []
    for c in cells:
        if "scalar" in c:
            out.append(dict(c))
            continue
        old = current(c["domain"], pid, c["path"])
        c = dict(c)
        c.pop("replaces", None)
        c.pop("corrects", None)
        own = c.pop("_why", None)
        if old.get("value") is not None:
            if old.get("value") == c["cell"].get("value") and c["path"].endswith("_pct"):
                continue
            c["corrects"] = own or why
        elif old.get("gap") not in (None, "not_collected"):
            c["replaces"] = "gap"
        out.append(c)
    if not out:
        print(pid, "nothing to change")
        return
    os.makedirs(APPLIED, exist_ok=True)
    p = f"{APPLIED}/{pid}-{tag}.json"
    json.dump({"place": pid, "cells": out}, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if dry:
        print("DRY", pid, [(c["path"], current(c["domain"], pid, c["path"]).get("value"), c["cell"]["value"])
                           for c in out])
        return
    r = subprocess.run(PY + [f"{ROOT}/scripts/fill_cells.py", p], capture_output=True, text=True, env=ENV, cwd=ROOT)
    txt = (r.stdout + r.stderr).strip()
    print(txt.splitlines()[-1] if txt else f"{pid}: no output")
    if r.returncode:
        print(txt)
        sys.exit(1)
