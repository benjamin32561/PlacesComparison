"""The one reader of ``PlacesComparison/data``.

Every route reads through a ``Store``. A file is parsed once and parsed again
only when its modification time changes, so research written by the scripts
shows up on the next request without a rebuild. A topic's rows are handed out
with every suburb reference resolved to its city's current cell (``cells.resolve``).
"""

from __future__ import annotations

import hashlib
import json
import threading
from pathlib import Path
from typing import Any

from .cells import resolve

DATA_ROOT = Path(__file__).resolve().parents[2] / "data"
DOMAINS: tuple[str, ...] = (
    "tax", "till", "rent", "crime", "cars", "place-facts", "flights", "healthcare", "climate", "antisemitism",
)


class Store:
    """Cached, change-aware access to the project's JSON data files.

    Parameters
    ----------
    root:
        The ``data`` folder. Defaults to ``PlacesComparison/data``.
    """

    def __init__(self, root: Path = DATA_ROOT) -> None:
        """Create a store over ``root``.

        Parameters
        ----------
        root:
            Folder that holds ``places.json``, ``domains/``, ``fx/``, ``tax/`` and ``geo/``.

        Returns
        -------
        None

        Raises
        ------
        This constructor does not raise. Missing files raise on first read.
        """
        self.root = root
        self._cache: dict[str, tuple[float, Any]] = {}
        self._resolved: dict[str, tuple[tuple[float, float], dict[str, Any]]] = {}
        self._lock = threading.Lock()

    def _read(self, rel: str) -> Any:
        """Parse one JSON file, reusing the parsed copy while its mtime is unchanged.

        Parameters
        ----------
        rel:
            Path relative to the data root, such as ``domains/tax.json``.

        Returns
        -------
        Any
            The parsed JSON document.

        Raises
        ------
        FileNotFoundError
            The file does not exist.
        json.JSONDecodeError
            The file is not valid JSON (for example while a script is writing it).
        """
        path = self.root / rel
        mtime = path.stat().st_mtime
        with self._lock:
            hit = self._cache.get(rel)
            if hit and hit[0] == mtime:
                return hit[1]
        doc = json.loads(path.read_text(encoding="utf-8"))
        with self._lock:
            self._cache[rel] = (mtime, doc)
        return doc

    def version(self) -> str:
        """A short fingerprint of every data file's modification time, for ETags.

        Returns
        -------
        str
            16 hex characters; changes whenever any data file changes.

        Raises
        ------
        This method does not raise; a missing optional file counts as absent.
        """
        h = hashlib.sha256()
        for rel in self.files():
            path = self.root / rel
            h.update(rel.encode())
            h.update(str(path.stat().st_mtime_ns if path.exists() else 0).encode())
        return h.hexdigest()[:16]

    def built(self) -> float:
        """The newest modification time among the data files.

        Returns
        -------
        float
            POSIX seconds.

        Raises
        ------
        This method does not raise.
        """
        return max((self.root / rel).stat().st_mtime for rel in self.files() if (self.root / rel).exists())

    def files(self) -> list[str]:
        """Every data file the API serves, relative to the data root.

        Returns
        -------
        list[str]
            Paths such as ``places.json`` and ``domains/tax.json``.

        Raises
        ------
        This method does not raise.
        """
        return (["places.json", "fx/policy.json", "tax/basket.json", "tax/basket_rules.json", "geo/places-geo.json",
                 "population/countries.json", "population/places.json"]
                + [f"domains/{d}.json" for d in DOMAINS]
                + sorted(f"law/{p.name}" for p in (self.root / "law").glob("*.json")))

    def places(self) -> list[dict[str, Any]]:
        """The 283 place rows from ``places.json``.

        Returns
        -------
        list[dict]
            Each row has id, name, kind, role, parent_id, country, region, basis.

        Raises
        ------
        FileNotFoundError, json.JSONDecodeError
            As in ``_read``.
        """
        return self._read("places.json")["places"]

    def domain(self, name: str) -> dict[str, dict[str, Any]]:
        """One topic's rows keyed by place id, with every suburb reference resolved.

        A suburb's ``{"inherit": "parent"}`` becomes its nearest city's current cell, labelled as the nearest city's
        figure (see ``cells.inherited``). The resolved rows are cached until the topic file or ``places.json`` changes.

        Parameters
        ----------
        name:
            One of ``DOMAINS``.

        Returns
        -------
        dict[str, dict]
            Place id to that place's nested cells. Treat it as read-only: it is shared between requests.

        Raises
        ------
        KeyError
            ``name`` is not a known domain.
        FileNotFoundError, json.JSONDecodeError
            As in ``_read``.
        """
        if name not in DOMAINS:
            raise KeyError(name)
        rel = f"domains/{name}.json"
        rows = self._read(rel)["places"]
        key = ((self.root / rel).stat().st_mtime, (self.root / "places.json").stat().st_mtime)
        with self._lock:
            hit = self._resolved.get(name)
            if hit and hit[0] == key:
                return hit[1]
        out = resolve(rows, self.places())
        with self._lock:
            self._resolved[name] = (key, out)
        return out

    def domain_meta(self, name: str) -> dict[str, Any]:
        """A topic file's header fields (as_of, source, merged_from), without its rows.

        Parameters
        ----------
        name:
            One of ``DOMAINS``.

        Returns
        -------
        dict
            The document minus ``places``.

        Raises
        ------
        KeyError
            ``name`` is not a known domain.
        """
        if name not in DOMAINS:
            raise KeyError(name)
        return {k: v for k, v in self._read(f"domains/{name}.json").items() if k != "places"}

    def fx(self) -> dict[str, Any]:
        """The locked FX policy: ``rates`` (units of currency per USD), ``as_of`` and sources.

        Returns
        -------
        dict
            The parsed ``fx/policy.json``.

        Raises
        ------
        FileNotFoundError, json.JSONDecodeError
            As in ``_read``.
        """
        return self._read("fx/policy.json")

    def basket(self) -> list[dict[str, Any]]:
        """The 44 basket lines (id, name, group, cat, qty, unit).

        Returns
        -------
        list[dict]
            In basket order.

        Raises
        ------
        FileNotFoundError, json.JSONDecodeError
            As in ``_read``.
        """
        return self._read("tax/basket.json")["skus"]

    def geo(self) -> dict[str, Any]:
        """Coordinates for places and airports from ``geo/places-geo.json``.

        Returns
        -------
        dict
            ``{"places": {id: {lat, lon, label_town, source}}, "airports": {iata: {lat, lon, name, source}}}``;
            empty maps when the file is absent.

        Raises
        ------
        json.JSONDecodeError
            The file exists but is not valid JSON.
        """
        if not (self.root / "geo/places-geo.json").exists():
            return {"places": {}, "airports": {}}
        return self._read("geo/places-geo.json")

    def tax_rules(self) -> list[dict[str, Any]]:
        """The basket VAT or sales-tax rules (``tax/basket_rules.json``).

        Returns
        -------
        list[dict]
            One jurisdiction per distinct rule: ``id``, ``applies_to`` (the exact place ids), ``prices_tax_inclusive``,
            ``standard``, ``rates`` by basket category, ``sku_rates`` for lines whose legal rate differs from their
            category's, ``sources`` and ``note``. A clothes rate may be a threshold rule (see ``derived.clothes_rate``).

        Raises
        ------
        FileNotFoundError, json.JSONDecodeError
            As in ``_read``.
        """
        return self._read("tax/basket_rules.json")["jurisdictions"]

    def law(self, prefix: str) -> dict[str, Any] | None:
        """A country's income law numbers (``law/<prefix>.json``), read by its module in ``income/``.

        Parameters
        ----------
        prefix:
            The place-id prefix of the country (``uk``, ``us``).

        Returns
        -------
        dict | None
            ``{"country", "currency", "year", "years": {year: table}, "places": {place id: parameters}}``, or None when
            the country has no law file.

        Raises
        ------
        json.JSONDecodeError
            The file exists but is not valid JSON.
        """
        if not (self.root / f"law/{prefix}.json").exists():
            return None
        return self._read(f"law/{prefix}.json")

    def populations(self) -> dict[str, dict[str, Any]]:
        """Population denominators (scripts/fetch_populations.py): ``countries`` by name and ``places`` by id.

        Returns
        -------
        dict
            ``{"countries": {name: {value, as_of, by_year, source}}, "places": {id: {value, as_of, by_year, covers_row,
            source, wikipedia} | {value: None, gap}}}``; empty maps when the files are absent.

        Raises
        ------
        json.JSONDecodeError
            A file exists but is not valid JSON.
        """
        out: dict[str, dict[str, Any]] = {"countries": {}, "places": {}}
        for k in out:
            if (self.root / f"population/{k}.json").exists():
                out[k] = self._read(f"population/{k}.json")[k]
        return out
