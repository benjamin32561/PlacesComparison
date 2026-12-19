"""The data checker: hard errors fail (exit 1); a short list of advisories is printed and never fails.

    python scripts/verify.py              # summary, errors, grouped advisories
    python scripts/verify.py --advisories # every advisory, one per line

Membership is data/places.json (cities and suburbs). Values are data/domains/*.json, keyed by place id; a cell is a
value, a gap, or (suburbs only) a reference to the nearest city's cell, as defined in api/places_api/cells.py. The basket
tax rules are data/tax/basket_rules.json.

Errors:
  - membership: unique ids; every suburb's parent is a city;
  - every place has a row in every topic, and every required field is a cell (or, on a suburb, a reference);
  - every stored cell passes cells.problems (the one cell schema); a reference's city has a cell at the same path;
  - a field that looks like a cell (has source or gap) has a value key;
  - a zero on something a resident pays has a note, citation or label saying why;
  - every place is named by exactly one basket tax rule;
  - the used-car price is empty everywhere (there is no listing rule);
  - a suburb's own value says it was read for that suburb (read_for, or its name in the note);
  - Israeli flight fields are the gap "destination" (Israel is the destination);
  - anti-Jewish crime is not in crime.json, healthcare is not in tax.json, and nothing about schools is collected;
  - nothing the income law computes is stored: no income tax or forced savings in tax.json (``LAW_FIELDS``), and a
    place's public health bill is stored exactly when its country's law module does not compute the health layer.

Advisories (grouped):
  - in a field that is local by nature (rent, climate, a city's own crime and road-death rates), the same value from the
    same source in two or more cities whose note does not name the city: a possible copy. Fields that are national by
    design (taxes, national price lists and counts, car prices) are not checked.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "api"))

import json  # noqa: E402
import re  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from typing import Any, Callable, Iterator  # noqa: E402

from places_api.cells import at, is_cell, is_ref, problems, resolve, walk  # noqa: E402
from places_api.income.core import module  # noqa: E402

DOMAINS = ("tax", "till", "rent", "crime", "cars", "place-facts", "flights", "healthcare", "climate", "antisemitism")
CRIME_RATES = ("homicide_per_100k", "robbery_per_100k", "assault_per_100k", "burglary_per_100k")
REQUIRED: dict[str, tuple[str, ...]] = {
    "tax": ("E_usd",),
    "rent": ("rent_per_m2_month_usd",),
    "cars": ("new_otr_local", "tax_on_new_usd", "used_otr_local"),
    "place-facts": ("transit", "car_needed", "nature", "tech_hours_week"),
    "flights": ("origin_airport", "dest_airport", "block_time_minutes", "stops", "fare_usd", "fare_date", "carrier"),
    "healthcare": ("other_annual_usd",),
    "climate": ("coldest_month_c", "hottest_month_c", "precip_mm_year", "winter_solstice_daylight_hours", "summer_humidity"),
    "antisemitism": ("police_incidents", "police_violent", "police_geo", "org_name", "org_incidents"),
    "crime": tuple(f"city.{f}" for f in CRIME_RATES) + tuple(f"patch.{f}" for f in CRIME_RATES)
    + ("terror_war.city_attempts", "terror_war.city_deaths", "terror_war.country_attempts", "terror_war.country_deaths",
       "roads.city_deaths_per_100k", "roads.country_deaths_per_100k"),
}
LAW_FIELDS = re.compile(r"^(A|B)_(usd|pct)$|_pct$")
ISRAEL = ("il-tel-aviv", "il-ramat-gan", "il-herzliya")
LOCAL = re.compile(r"^(rent\.|climate\.|crime\.(city|patch)\.|crime\.roads\.city_)")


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


def value_cells(row: Any) -> Iterator[tuple[str, dict[str, Any]]]:
    """Every value or gap cell in a row, with its dotted path (references are left out).

    Parameters
    ----------
    row:
        A place's row in a topic.

    Returns
    -------
    Iterator[tuple[str, dict]]
        ``(dotted path, cell)`` pairs.

    Raises
    ------
    This function does not raise.
    """
    for path, c in walk(row):
        if is_cell(c):
            yield ".".join(path), c


def resident_pays(domain: str, path: str) -> bool:
    """True for fields where a zero means "the resident pays nothing", which needs the statute or table that says so.

    Parameters
    ----------
    domain:
        Topic name.
    path:
        Dotted field path.

    Returns
    -------
    bool

    Raises
    ------
    This function does not raise.
    """
    if domain in ("tax", "till", "rent", "healthcare"):
        return True
    return (domain, path) in {("cars", "new_otr_local"), ("cars", "tax_on_new_usd"), ("flights", "fare_usd")}


def stray_fields(o: Any, path: str = "") -> Iterator[str]:
    """Paths of dicts that look like a cell (they have ``source`` or ``gap``) but have no ``value`` key.

    Parameters
    ----------
    o:
        A row or a nested part of one.
    path:
        The dotted path to ``o`` (used by the recursion).

    Returns
    -------
    Iterator[str]
        Dotted paths.

    Raises
    ------
    This function does not raise.
    """
    if not isinstance(o, dict) or is_ref(o):
        return
    if ("gap" in o or "source" in o) and "value" not in o:
        yield path
    for k, v in o.items():
        yield from stray_fields(v, f"{path}.{k}" if path else k)


def check_membership(rows: list[dict[str, Any]], error: Callable[[str], None]) -> None:
    """Membership rules: unique ids, known kinds, every suburb's parent is a city.

    Parameters
    ----------
    rows:
        ``places.json`` rows.
    error:
        Records one error.

    Returns
    -------
    None

    Raises
    ------
    This function does not raise.
    """
    ids = [r["id"] for r in rows]
    by_id = {r["id"]: r for r in rows}
    for pid, n in Counter(ids).items():
        if n > 1:
            error(f"places: duplicate id {pid}")
    for r in rows:
        if r["kind"] not in ("city", "suburb"):
            error(f"places: {r['id']} has kind {r['kind']!r}")
        if r["kind"] == "suburb" and (by_id.get(r.get("parent_id")) or {}).get("kind") != "city":
            error(f"places: suburb {r['id']} has parent {r.get('parent_id')!r}, which is not a city")


def check_domain(d: str, rows: dict[str, Any], by_id: dict[str, dict[str, Any]], skus: list[str],
                 error: Callable[[str], None], stats: Counter) -> None:
    """One topic's rules: rows, required fields, the cell schema, references, zeros, suburbs naming themselves.

    Parameters
    ----------
    d:
        Topic name.
    rows:
        The topic's stored rows by place id.
    by_id:
        Place rows by id.
    skus:
        The basket line ids (the required fields of ``till``).
    error:
        Records one error.
    stats:
        Counts of sourced values, gaps and references, updated in place.

    Returns
    -------
    None

    Raises
    ------
    This function does not raise.
    """
    for pid in by_id:
        if pid not in rows:
            error(f"{d}: no row for {pid}")
    for pid in rows:
        if pid not in by_id:
            error(f"{d}: row {pid} is not a place")
    required = tuple(f"skus.{s}" for s in skus) if d == "till" else REQUIRED[d]
    for pid, row in rows.items():
        if pid not in by_id:
            continue
        place = by_id[pid]
        suburb = place["kind"] == "suburb"
        for f in required:
            c = at(row, f.split("."))
            if not (is_cell(c) or (suburb and is_ref(c))):
                error(f"{d} {pid}: {f} is missing or not a cell")
        for p in stray_fields(row):
            error(f"{d} {pid} {p}: has source or gap but no value key")
        for path, c in walk(row):
            where = f"{d} {pid} {'.'.join(path)}"
            for problem in problems(c, suburb):
                error(f"{where}: {problem}")
            if is_ref(c):
                stats["reference"] += 1
                if suburb and not is_cell(at(rows.get(place["parent_id"]), path)):
                    error(f"{where}: references {place['parent_id']}, which has no cell there")
                continue
            v = c.get("value")
            if v is None:
                stats["gap"] += 1
                continue
            stats["sourced"] += 1
            dotted = ".".join(path)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and v == 0 and resident_pays(d, dotted):
                why = c.get("note") or c.get("citation") or c.get("label")
                if not why and dotted.endswith("_pct"):
                    sibling = row.get(dotted[:-4] + "_usd") or {}
                    why = sibling.get("note") or sibling.get("citation")
                if not why:
                    error(f"{where}: the resident pays 0, with no note saying which statute or table says so")
            if suburb:
                text = " ".join(str(c.get(k) or "") for k in ("note", "citation"))
                if c.get("read_for") != pid and place["name"].lower() not in text.lower():
                    error(f"{where}: the value does not say it was read for {place['name']}")


def check_rules(by_id: dict[str, dict[str, Any]], error: Callable[[str], None]) -> None:
    """Every place is named by exactly one basket tax rule, and every name is a place.

    Parameters
    ----------
    by_id:
        Place rows by id.
    error:
        Records one error.

    Returns
    -------
    None

    Raises
    ------
    FileNotFoundError, json.JSONDecodeError
        The rules file is missing or not valid JSON.
    """
    rules = load(ROOT / "data" / "tax" / "basket_rules.json")["jurisdictions"]
    named = Counter(pid for j in rules for pid in j["applies_to"])
    for pid in by_id:
        if named[pid] != 1:
            error(f"basket_rules: {pid} is named by {named[pid]} rules (exactly one needed)")
    for pid in named:
        if pid not in by_id:
            error(f"basket_rules: {pid} is not a place")


def check_scope(doms: dict[str, Any], error: Callable[[str], None]) -> None:
    """What is not collected, or collected elsewhere: used cars, Israeli flights, anti-Jewish crime, health, schools.

    Parameters
    ----------
    doms:
        Every topic's stored rows by name.
    error:
        Records one error.

    Returns
    -------
    None

    Raises
    ------
    This function does not raise.
    """
    for pid, row in doms["cars"].items():
        if (row.get("used_otr_local") or {}).get("value") is not None:
            error(f"cars {pid}: the used price is filled; there is no listing rule")
    for pid in ISRAEL:
        for f in REQUIRED["flights"]:
            c = doms["flights"][pid][f]
            if c.get("value") is not None or c.get("gap") != "destination":
                error(f"flights {pid} {f}: must be the gap 'destination'")
    for pid, row in doms["crime"].items():
        for path, _ in value_cells(row):
            if re.search(r"antisemit|jewish|anti_jew", path, re.I):
                error(f"crime {pid} {path}: anti-Jewish crime belongs in antisemitism.json")
    for pid, row in doms["tax"].items():
        for k in row:
            if re.search(r"health|insur|premium", k, re.I):
                error(f"tax {pid} {k}: healthcare is not tax")
            if LAW_FIELDS.search(k):
                error(f"tax {pid} {k}: computed by the income law (api/places_api/income), never stored")
    for pid, row in doms["healthcare"].items():
        mod = module(pid)
        if mod is None:
            error(f"healthcare {pid}: no income-law module for its country")
            continue
        computed, stored = "health" in mod.LAYERS, "public_annual_usd" in row
        if computed and stored:
            error(f"healthcare {pid} public_annual_usd: the income law computes the health layer, so it is not stored")
        if not computed and not stored:
            error(f"healthcare {pid}: public_annual_usd is missing (a flat premium the law module does not compute)")
    for p in (ROOT / "data").rglob("*.json"):
        if "school" in p.name.lower():
            error(f"{p}: schools are not collected")
    for d, rows in doms.items():
        for pid, row in rows.items():
            for path, _ in value_cells(row):
                if "school" in path.lower():
                    error(f"{d} {pid} {path}: schools are not collected")


def possible_copies(doms: dict[str, Any], by_id: dict[str, dict[str, Any]]) -> list[tuple[str, str, str]]:
    """Advisory: in a local field (``LOCAL``), the same numeric value from the same source in two or more cities, where a
    city's note does not name it.

    Parameters
    ----------
    doms:
        Every topic's stored rows by name.
    by_id:
        Place rows by id.

    Returns
    -------
    list[tuple[str, str, str]]
        ``(topic.field, place id, text)`` per suspect cell.

    Raises
    ------
    This function does not raise.
    """
    seen: dict[tuple[str, str, Any, Any], list[tuple[str, dict[str, Any]]]] = defaultdict(list)
    for d, rows in doms.items():
        for pid, row in rows.items():
            if by_id.get(pid, {}).get("kind") != "city":
                continue
            for path, c in value_cells(row):
                v = c.get("value")
                if isinstance(v, (int, float)) and not isinstance(v, bool) and LOCAL.match(f"{d}.{path}"):
                    seen[(d, path, v, c.get("source"))].append((pid, c))
    out = []
    for (d, path, v, _), hits in seen.items():
        if len(hits) < 2:
            continue
        for pid, c in hits:
            text = " ".join(str(c.get(k) or "") for k in ("note", "citation"))
            name = by_id[pid]["name"].split(",")[0].split("/")[0].strip()
            if c.get("read_for") != pid and name.lower() not in text.lower():
                out.append((f"{d}.{path}", pid, f"{v} from the same source as {len(hits) - 1} other city(ies)"))
    return out


def main() -> int:
    """Run every check, print the summary, the errors and the advisories.

    Returns
    -------
    int
        1 when any error was found, else 0.

    Raises
    ------
    FileNotFoundError, json.JSONDecodeError
        A data file is missing or not valid JSON.
    """
    errors: list[str] = []
    rows = load(ROOT / "data" / "places.json")["places"]
    by_id = {r["id"]: r for r in rows}
    check_membership(rows, errors.append)
    skus = [s["id"] for s in load(ROOT / "data" / "tax" / "basket.json")["skus"]]
    doms = {d: load(ROOT / "data" / "domains" / f"{d}.json")["places"] for d in DOMAINS}
    stats = {d: Counter() for d in DOMAINS}
    for d in DOMAINS:
        check_domain(d, doms[d], by_id, skus, errors.append, stats[d])
    check_rules(by_id, errors.append)
    check_scope(doms, errors.append)
    advisories = possible_copies(doms, by_id)

    till = resolve(doms["till"], rows)
    complete = sum(1 for pid in by_id if all(
        (c := (till[pid].get("skus") or {}).get(s) or {}).get("value") is not None
        or (s == "uniqlo_tee" and c.get("gap_kind") == "no_store") for s in skus))
    kinds = Counter(r["kind"] for r in rows)
    print(f"places {len(rows)}: {kinds['city']} cities, {kinds['suburb']} suburbs; complete baskets {complete}")
    print("cells by topic: sourced / gap / suburb reference")
    for d in DOMAINS:
        s = stats[d]
        print(f"  {d:13} {s['sourced']:6} {s['gap']:6} {s['reference']:6}")
    if advisories:
        groups = Counter(field for field, _, _ in advisories)
        print(f"ADVISORY {len(advisories)} possible copies in {len(groups)} fields (python scripts/verify.py --advisories):")
        for field, n in groups.most_common(8):
            pid, text = next((p, t) for f, p, t in advisories if f == field)
            print(f"  {field}: {n}, e.g. {pid} = {text}")
        if "--advisories" in sys.argv:
            for field, pid, text in advisories:
                print(f"    {field} {pid}: {text}")
    if errors:
        print(f"ERROR {len(errors)}")
        for e in errors[:60]:
            print(f"  {e}")
        if len(errors) > 60:
            print(f"  ... {len(errors) - 60} more")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
