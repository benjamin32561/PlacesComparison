"""Where the research tools find the project and keep their working files.

``ROOT`` is the PlacesComparison folder. ``HERE`` is this ``research`` folder. Agent patches go in ``HERE/patches/<task>/``
and downloads in ``HERE/dl_<task>/``; both are git-ignored (the applied values and their evidence live in
``data/domains/*.json`` and ``data/domains/_fill-log.jsonl``).
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent.as_posix()
ROOT = Path(__file__).resolve().parents[1].as_posix()
