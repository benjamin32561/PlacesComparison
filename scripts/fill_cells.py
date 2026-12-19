"""Apply researched cells to data/domains/*.json for one place, safely.

    python scripts/fill_cells.py path/to/patch.json

Patch format:
    {"place": "uk-manchester",
     "cells": [
        {"domain": "tax", "path": "E_usd", "cell": {"value": 2343.28, "source": "...", ...},
         "replaces": "gap"},            # required when the old cell is a named gap (not not_collected)
        {"domain": "till", "path": "skus.milk_1l", "cell": {...}, "corrects": "why"},   # replacing a sourced value
        {"domain": "crime", "path": "patch.name", "scalar": null}   # a plain (non-cell) field
     ]}

Rules enforced here (scripts/verify.py checks the whole data set afterwards):
  - every new cell passes ``cells.problems`` (the one cell schema);
  - a sourced value is replaced only with a stated reason (``corrects``), which is logged;
  - a named gap is replaced only with ``"replaces": "gap"`` (``not_collected`` can be replaced freely);
  - a suburb's reference to its city's cell may be replaced by the suburb's own reading;
  - one writer at a time machine-wide (a lock file), and every file is written atomically (temporary file, then rename),
    so the API never reads a half-written file;
  - every change is appended to data/domains/_fill-log.jsonl;
  - verify.py runs after the patch; if it fails, every file is restored and the patch is rejected.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "api"))

import json  # noqa: E402
import os  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from contextlib import contextmanager  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from typing import Any, Iterator  # noqa: E402

from places_api.cells import is_cell, problems  # noqa: E402

DOM = ROOT / "data" / "domains"
LOG = DOM / "_fill-log.jsonl"
LOCK = DOM / ".write.lock"


def load(path: Path) -> Any:
    """Parse a JSON file.

    Parameters
    ----------
    path:
        The file.

    Returns
    -------
    Any
        The parsed document.

    Raises
    ------
    FileNotFoundError, json.JSONDecodeError
        The file is missing or not valid JSON.
    """
    return json.loads(path.read_text(encoding="utf-8"))


def write_atomic(path: Path, text: str) -> None:
    """Replace a file's content in one step: write a temporary file beside it, then rename it over the original.

    A reader (the API) sees either the old file or the new one, never a half-written one.

    Parameters
    ----------
    path:
        The file to replace.
    text:
        Its new content.

    Returns
    -------
    None

    Raises
    ------
    OSError
        The temporary file cannot be written or renamed.
    """
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def alive(pid: int) -> bool:
    """True when a process with this id is running.

    Parameters
    ----------
    pid:
        A process id.

    Returns
    -------
    bool

    Raises
    ------
    This function does not raise.
    """
    try:
        os.kill(pid, 0)
    except PermissionError:
        return True
    except OSError:
        return False
    return True


@contextmanager
def write_lock(wait_s: float = 600.0) -> Iterator[None]:
    """Hold the machine-wide data write lock: one writer at a time.

    The lock is a file created exclusively, holding the writer's process id. A lock whose process has gone is
    reclaimed. The lock is released on every exit path.

    Parameters
    ----------
    wait_s:
        How long to wait for another writer to finish.

    Returns
    -------
    Iterator[None]
        A context in which this process is the only writer.

    Raises
    ------
    TimeoutError
        Another live writer held the lock for longer than ``wait_s``.
    """
    start = time.monotonic()
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            break
        except FileExistsError:
            try:
                owner = int(LOCK.read_text(encoding="utf-8").strip() or 0)
            except (OSError, ValueError):
                owner = 0
            if owner and not alive(owner):
                LOCK.unlink(missing_ok=True)
                continue
            if time.monotonic() - start > wait_s:
                raise TimeoutError(f"another writer (pid {owner}) holds {LOCK}")
            time.sleep(0.5)
    try:
        yield
    finally:
        LOCK.unlink(missing_ok=True)


def apply(patch: dict[str, Any], places: dict[str, dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Apply a patch's cells to the domain documents in memory.

    Parameters
    ----------
    patch:
        ``{"place", "cells": [...]}`` as in the module docstring.
    places:
        Place rows by id.

    Returns
    -------
    tuple[dict, list[dict]]
        The changed domain documents by name, and one log entry per change.

    Raises
    ------
    ValueError
        A cell breaks a rule; the message names the domain, path and rule.
    """
    pid = patch["place"]
    if pid not in places:
        raise ValueError(f"unknown place {pid}")
    suburb = places[pid]["kind"] == "suburb"
    docs: dict[str, Any] = {}
    log: list[dict[str, Any]] = []
    for ch in patch["cells"]:
        d = ch["domain"]
        if d not in docs:
            docs[d] = load(DOM / f"{d}.json")
        holder = docs[d]["places"][pid]
        keys = ch["path"].split(".")
        for k in keys[:-1]:
            holder = holder.setdefault(k, {})
        old = holder.get(keys[-1])
        where = f"{d} {ch['path']}"
        if "scalar" in ch:
            holder[keys[-1]] = ch["scalar"]
            log.append({"domain": d, "path": ch["path"], "old": old, "new": ch["scalar"]})
            continue
        new = ch["cell"]
        bad = problems(new, suburb)
        if bad:
            raise ValueError(f"{where}: {'; '.join(bad)}")
        if is_cell(old) and old.get("value") is not None and not ch.get("corrects"):
            raise ValueError(f"{where}: already sourced ({old.get('value')!r}); a correction needs \"corrects\" with the reason")
        if is_cell(old) and old.get("gap") not in (None, "not_collected") and ch.get("replaces") != "gap":
            raise ValueError(f"{where}: replaces a named gap; set \"replaces\": \"gap\" if that page was never read")
        holder[keys[-1]] = new
        log.append({"domain": d, "path": ch["path"], "old": old, "new": new,
                    **({"corrects": ch["corrects"]} if ch.get("corrects") else {})})
    return docs, log


def main() -> int:
    """Apply one patch file under the write lock, check the data, and keep or roll back.

    Returns
    -------
    int
        0 when the patch is applied and the checker passes; 1 when the patch is rejected or rolled back.

    Raises
    ------
    TimeoutError
        Another writer held the lock too long.
    """
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    patch = load(Path(sys.argv[1]))
    places = {p["id"]: p for p in load(ROOT / "data" / "places.json")["places"]}
    with write_lock():
        try:
            docs, log = apply(patch, places)
        except ValueError as e:
            print(f"REJECT {e}")
            return 1
        backups = {d: (DOM / f"{d}.json").read_text(encoding="utf-8") for d in docs}
        for d, doc in docs.items():
            write_atomic(DOM / f"{d}.json", json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verify.py")], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if r.returncode != 0:
            for d, text in backups.items():
                write_atomic(DOM / f"{d}.json", text)
            errors = [ln for ln in r.stdout.splitlines() if ln.startswith(("ERROR", "  "))]
            print("verify failed; patch rolled back:")
            print("\n".join(errors[:20]))
            return 1
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with LOG.open("a", encoding="utf-8") as f:
            for e in log:
                f.write(json.dumps({"at": stamp, "place": patch["place"], **e}, ensure_ascii=False) + "\n")
    print(f"{patch['place']}: {len(log)} change(s) applied; verify OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
