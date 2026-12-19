"""What a data cell is, and how a suburb's reference to its city becomes a cell.

A place's row in ``data/domains/<topic>.json`` holds cells, possibly nested in sections (``city``, ``skus``). There are
three kinds of cell:

- a **value**: ``{"value": <number|string|bool>, "source": ..., ...}``, read for this place;
- a **gap**: ``{"value": null, "gap": "<why there is no value>", ...}``;
- a **reference** (suburbs only): ``{"inherit": "parent"}``, optionally with ``own_search`` (what the suburb's own
  search found). It means "this suburb takes its nearest city's cell". It is resolved when read, so a suburb always
  shows its city's current value and never a stale copy.

Method fields take values from fixed lists, so one kind of reading has one name:

- ``price_kind``: how a basket price was read (``PRICE_KINDS``);
- ``estimate_kind``: why a value is an estimate (``ESTIMATE_KINDS``, with the words the site prints);
- ``source_class``: the kind of source (``SOURCE_CLASSES``);
- ``gap_kind``: a gap that is a fact about the place (``GAP_KINDS``).

The API, the data checker (``scripts/verify.py``) and the writer (``scripts/fill_cells.py``) use these definitions;
``problems`` is the one validator of a stored cell.
"""

from __future__ import annotations

import copy
import re
from typing import Any, Iterator

INHERIT = "parent"
PRICE_KINDS: dict[str, str] = {
    "regular": "A shop's regular shelf price at a named store (not a sale price).",
    "national_chain_list": "A chain's one national price list, at a branch inside the place.",
    "chain_fallback": "Another named chain in the place, because the locked chain could not be read.",
    "venue_median": "The median of ordinary venues' own published menus inside the place.",
    "venue_single": "One ordinary venue's own published menu (fewer readable venues).",
    "in_store_index": "The Economist's Big Mac index: the national in-store price.",
}
ESTIMATE_KINDS: dict[str, dict[str, str]] = {
    "parent_city": {"text": "Estimate: the nearest city's figure", "short": "Nearest city"},
    "containing_unit": {"text": "Estimate: the figure for a wider official area", "short": "Wider official area"},
    "constructed_itinerary": {"text": "Estimate: a connection built from published schedules", "short": "Built from schedules"},
    "published_route_page": {"text": "Estimate: an itinerary read from a published route page", "short": "Route page"},
    "published_timetable": {"text": "Estimate: an itinerary read from an airline's published timetable", "short": "Airline timetable"},
    "assumed_45m2": {"text": "Estimate: a one-bed rent ÷ 45 m²", "short": "One-bed ÷ 45 m²"},
    "assumed_weight": {"text": "Estimate: a per-piece price ÷ an assumed weight", "short": "Assumed weight"},
    "portal_average": {"text": "Estimate: an asking-rent average over all flat sizes, from a property portal or trade body",
                       "short": "Portal average"},
    "mean_rent_over_mean_area": {"text": "Estimate: the official mean rent ÷ the official mean flat size",
                                 "short": "Mean rent ÷ mean size"},
}
SOURCE_CLASSES: dict[str, str] = {
    "named_store": "A named shop's own page for this place.",
    "official_avg": "An official statistical office's average price.",
}
GAP_KINDS: dict[str, str] = {"no_store": "The brand has no store in the place, so the line is left out of the basket."}
CURRENCY = re.compile(r"^[A-Z]{3}$")
REF_KEYS = {"inherit", "own_search"}
RESOLVED_ONLY = {"copied_from"}


def is_cell(o: Any) -> bool:
    """True for a value or gap cell: a dict with a ``value`` key.

    Parameters
    ----------
    o:
        Anything.

    Returns
    -------
    bool

    Raises
    ------
    This function does not raise.
    """
    return isinstance(o, dict) and "value" in o


def is_ref(o: Any) -> bool:
    """True for a suburb's reference to its nearest city's cell: a dict with ``"inherit": "parent"``.

    Parameters
    ----------
    o:
        Anything.

    Returns
    -------
    bool

    Raises
    ------
    This function does not raise.
    """
    return isinstance(o, dict) and o.get("inherit") == INHERIT


def problems(cell: Any, suburb: bool) -> list[str]:
    """Everything wrong with one stored cell or reference, as sentences (empty when it is valid).

    Rules: a value has a non-empty ``source``; a null value has a non-empty ``gap``; method fields take values from
    the fixed lists; ``estimate`` is a boolean and an ``estimate_kind`` implies it; ``currency`` is an ISO code;
    ``venues`` is a list of venues with a name; no field is stored as null except ``value``; ``copied_from`` exists only
    on resolved cells. A reference sits only on a suburb and carries only ``inherit`` and ``own_search``.

    Parameters
    ----------
    cell:
        A stored cell or reference (a dict with ``value``, or with ``inherit``).
    suburb:
        True when the place is a suburb (only suburbs may hold references).

    Returns
    -------
    list[str]
        The problems found, in a fixed order.

    Raises
    ------
    This function does not raise.
    """
    if is_ref(cell):
        out = [] if suburb else ["a reference on a city"]
        extra = set(cell) - REF_KEYS
        return out + ([f"a reference with other fields: {sorted(extra)}"] if extra else [])
    if not is_cell(cell):
        return ["not a cell"]
    out: list[str] = []
    v = cell["value"]
    if v is None and not str(cell.get("gap") or "").strip():
        out.append("null with no gap")
    if v is not None and not str(cell.get("source") or "").strip():
        out.append(f"value {v!r} with no source")
    for field, allowed in (("price_kind", PRICE_KINDS), ("estimate_kind", ESTIMATE_KINDS),
                           ("source_class", SOURCE_CLASSES), ("gap_kind", GAP_KINDS)):
        if field in cell and cell[field] not in allowed:
            out.append(f"{field} {cell[field]!r} is not one of {sorted(allowed)}")
    if cell.get("citation") in SOURCE_CLASSES:
        out.append(f"citation {cell['citation']!r} is a source class (store it as source_class)")
    if "estimate" in cell and not isinstance(cell["estimate"], bool):
        out.append("estimate is not true or false")
    if cell.get("estimate_kind") and cell.get("estimate") is not True:
        out.append("an estimate_kind without estimate: true")
    if "currency" in cell and not (isinstance(cell["currency"], str) and CURRENCY.match(cell["currency"])):
        out.append(f"currency {cell['currency']!r} is not an ISO code")
    if "venues" in cell and not (isinstance(cell["venues"], list) and all(isinstance(x, dict) and x.get("name") for x in cell["venues"])):
        out.append("venues is not a list of named venues")
    nulls = sorted(k for k, x in cell.items() if x is None and k != "value")
    if nulls:
        out.append(f"fields stored as null: {nulls}")
    if RESOLVED_ONLY & set(cell):
        out.append("copied_from on a stored cell (a suburb takes its city's cell through a reference)")
    return out


def walk(row: Any, path: tuple[str, ...] = ()) -> Iterator[tuple[tuple[str, ...], dict[str, Any]]]:
    """Yield every cell and reference inside a row, with its path.

    Parameters
    ----------
    row:
        A place's row in a topic, or a nested part of one.
    path:
        The keys that lead to ``row`` (used by the recursion).

    Returns
    -------
    Iterator[tuple[tuple[str, ...], dict]]
        ``(path, cell_or_reference)`` pairs, in the row's order.

    Raises
    ------
    This function does not raise.
    """
    if is_cell(row) or is_ref(row):
        yield path, row
    elif isinstance(row, dict):
        for k, v in row.items():
            yield from walk(v, path + (k,))


def at(row: Any, path: tuple[str, ...] | list[str]) -> Any:
    """Follow a path into a nested row.

    Parameters
    ----------
    row:
        A place's row, or None.
    path:
        Keys to follow.

    Returns
    -------
    Any
        The value at the path, or None when any step is missing.

    Raises
    ------
    This function does not raise.
    """
    o: Any = row
    for k in path:
        if not isinstance(o, dict):
            return None
        o = o.get(k)
    return o


def inherited(ref: dict[str, Any], city_cell: Any, city_id: str, city_name: str, pid: str) -> dict[str, Any]:
    """The cell a suburb's reference stands for: its city's cell, labelled as the nearest city's figure.

    Parameters
    ----------
    ref:
        The suburb's reference (``{"inherit": "parent", "own_search"?: ...}``).
    city_cell:
        The city's cell at the same path (a value or gap cell), or None when the city has no such field.
    city_id, city_name:
        The nearest city.
    pid:
        The suburb.

    Returns
    -------
    dict
        A copy of the city's cell with ``copied_from``, ``read_for`` (the suburb), ``estimate: true`` and
        ``estimate_kind: "parent_city"``, and a note that names the city (and the suburb's own search when recorded),
        followed by the city cell's own note (which says, for example, that the city's figure is a national index).
        When the city has no value, a gap that says so.

    Raises
    ------
    This function does not raise.
    """
    own = ref.get("own_search")
    if not is_cell(city_cell) or city_cell.get("value") is None:
        why = city_cell.get("gap") if is_cell(city_cell) else "the city has no such field"
        return {"value": None, "gap": f"Takes {city_name}'s figure, and {city_name} has none: {why}",
                "copied_from": city_id, "read_for": pid}
    out = copy.deepcopy(city_cell)
    out.update({"copied_from": city_id, "read_for": pid, "estimate": True, "estimate_kind": "parent_city",
                "note": f"Nearest city's figure: {city_name}."
                        + (f" The suburb's own search: {own}" if own else "")
                        + (f" City cell note: {city_cell['note']}" if city_cell.get("note") else "")})
    return out


def resolve(rows: dict[str, Any], places: list[dict[str, Any]]) -> dict[str, Any]:
    """A topic's rows with every suburb reference replaced by the cell it stands for.

    Rows without references are returned as they are (not copied); a row with references is copied once.

    Parameters
    ----------
    rows:
        The topic's rows by place id, as stored.
    places:
        The place list (``id``, ``name``, ``parent_id``).

    Returns
    -------
    dict
        The rows by place id, references resolved.

    Raises
    ------
    KeyError
        A reference on a place without a parent city (the data checker reports this first).
    """
    place = {p["id"]: p for p in places}
    out: dict[str, Any] = {}
    for pid, row in rows.items():
        refs = [path for path, c in walk(row) if is_ref(c)]
        if not refs:
            out[pid] = row
            continue
        row = copy.deepcopy(row)
        city_id = place[pid]["parent_id"]
        for path in refs:
            holder = at(row, path[:-1]) if len(path) > 1 else row
            holder[path[-1]] = inherited(holder[path[-1]], at(rows.get(city_id), path), city_id,
                                         place[city_id]["name"], pid)
        out[pid] = row
    return out
