"""Numbers the site derives from cells, each with the sentence that says how.

- Basket tax per line: which tax (VAT, sales tax, GST/HST, consumption tax), its rate, and whether the shelf price
  already includes it; the price paid at the till; a year of each basket group at the till.
- Counts from rates (crime): the source's own count, else the rate × the population it is per.
- Rates from counts (antisemitism): the count ÷ the population of the area it covers × 100,000.

The tax rules are data/tax/basket_rules.json (one rule per jurisdiction, with the exact places it applies to); the
populations are data/population/*.json (scripts/fetch_populations.py).
"""

from __future__ import annotations

import re
from typing import Any

CANADA_HST = {"ca-on", "ca-ns"}
CANADA_SECOND = {"ca-bc": "PST", "ca-mb": "RST", "ca-qc": "QST"}


def clothes_rate(rate: Any, price_usd: float) -> float:
    """The effective rate on one clothing item.

    Below a threshold the item pays ``rate_if_under`` (default 0); at or above it either the whole price pays
    ``rate_if_over`` (New York) or only the excess pays ``rate_on_excess`` (Massachusetts).

    Parameters
    ----------
    rate:
        A number, or a threshold rule.
    price_usd:
        The item's shelf price in dollars.

    Returns
    -------
    float
        The rate as a fraction of the shelf price.

    Raises
    ------
    KeyError
        A threshold rule without ``threshold_usd``.
    """
    if isinstance(rate, dict):
        thr = float(rate["threshold_usd"])
        if price_usd < thr:
            return float(rate.get("rate_if_under", rate.get(f"rate_if_under_{int(thr)}", 0.0)) or 0.0)
        if "rate_on_excess" in rate:
            return float(rate["rate_on_excess"]) * (price_usd - thr) / price_usd
        return float(rate["rate_if_over"])
    return float(rate)


def tax_in_price(shelf: float, rate: float, inclusive: bool) -> float:
    """The tax one shelf price carries, in the shelf price's own unit.

    Where shelf prices include the tax (VAT countries) the tax is the part of the price above its pre-tax amount:
    ``shelf × rate / (1 + rate)``. Where they exclude it (US and Canadian sales taxes) the tax is added at the till:
    ``shelf × rate``.

    Parameters
    ----------
    shelf:
        The shelf price (any currency; the result is in the same one).
    rate:
        The line's tax rate as a fraction (``0.18`` for 18%).
    inclusive:
        True when the shelf price already includes the tax.

    Returns
    -------
    float
        The tax amount; 0 for a zero rate.

    Raises
    ------
    This function does not raise.
    """
    if not rate:
        return 0.0
    return shelf * rate / (1.0 + rate) if inclusive else shelf * rate


def tax_name(jurisdiction: str, country: str, rate: float) -> str:
    """The name of the tax inside (or added to) a basket price.

    Parameters
    ----------
    jurisdiction:
        The rule id (``ca-on``, ``us-d-albany``, ``fr``).
    country:
        The place's country.
    rate:
        The line's rate as a fraction.

    Returns
    -------
    str
        ``Sales tax``, ``HST``, ``GST``, ``GST + PST``, ``Consumption tax`` or ``VAT``.

    Raises
    ------
    This function does not raise.
    """
    if country == "United States":
        return "Sales tax"
    if country == "Canada":
        if jurisdiction in CANADA_HST:
            return "HST" if rate > 0.051 else "GST"
        second = CANADA_SECOND.get(jurisdiction)
        return f"GST + {second}" if second and rate > 0.051 else "GST"
    if country == "Japan":
        return "Consumption tax"
    return "VAT"


class TaxRules:
    """The basket tax rule of every place.

    Parameters
    ----------
    jurisdictions:
        ``Store.tax_rules()``: every jurisdiction with the places it applies to.
    places:
        ``Store.places()``.
    """

    def __init__(self, jurisdictions: list[dict[str, Any]], places: list[dict[str, Any]]) -> None:
        """Index each place's jurisdiction from the rules' ``applies_to`` lists.

        Parameters
        ----------
        jurisdictions, places:
            As in the class docstring.

        Returns
        -------
        None

        Raises
        ------
        This constructor does not raise. A place no rule names has no rule (``self.rule[pid]`` is None), and its
        basket lines get no tax (the data checker reports that as an error).
        """
        by_place = {pid: j for j in jurisdictions for pid in j["applies_to"]}
        self.country = {p["id"]: p["country"] for p in places}
        self.rule: dict[str, dict[str, Any] | None] = {p["id"]: by_place.get(p["id"]) for p in places}

    def standard(self, pid: str) -> float | None:
        """A place's standard VAT or sales-tax rate.

        Parameters
        ----------
        pid:
            Place id.

        Returns
        -------
        float | None
            The rate as a fraction, or None when the place has no rule or its rule has no standard rate (Gibraltar).

        Raises
        ------
        This method does not raise.
        """
        j = self.rule.get(pid)
        return None if not j or j.get("standard") is None else float(j["standard"])

    def line(self, pid: str, sku: dict[str, Any], shelf_usd: float, cell: dict[str, Any]) -> dict[str, Any] | None:
        """The tax on one basket line.

        Parameters
        ----------
        pid:
            Place id.
        sku:
            The basket line (id, cat).
        shelf_usd:
            The shelf price in dollars (the clothes thresholds are in dollars).
        cell:
            The till cell (``price_includes_tax`` overrides the rule).

        Returns
        -------
        dict | None
            ``{"n": name, "r": rate, "i": included in the shelf price, "j": rule id}``, or None without a rule.

        Raises
        ------
        This method does not raise.
        """
        j = self.rule.get(pid)
        if not j:
            return None
        raw = (j.get("sku_rates") or {}).get(sku["id"], (j.get("rates") or {}).get(sku["cat"], j.get("standard")))
        if raw is None:
            return None
        rate = clothes_rate(raw, shelf_usd) if sku["cat"] == "clothes" else float(raw)
        incl = bool(cell.get("price_includes_tax")) or bool(j.get("prices_tax_inclusive"))
        return {"n": tax_name(j["id"], self.country.get(pid, ""), rate), "r": round(rate, 5), "i": incl, "j": j["id"]}


class Populations:
    """Population denominators by country and place.

    Parameters
    ----------
    pops:
        ``Store.populations()``.
    places:
        ``Store.places()``.
    """

    def __init__(self, pops: dict[str, dict[str, Any]], places: list[dict[str, Any]]) -> None:
        """Index the files.

        Parameters
        ----------
        pops, places:
            As in the class docstring.

        Returns
        -------
        None

        Raises
        ------
        This constructor does not raise.
        """
        self.countries = pops.get("countries") or {}
        self.places = pops.get("places") or {}
        self.name = {p["id"]: p["name"] for p in places}

    @staticmethod
    def _nearest(rec: dict[str, Any], year: int | None) -> tuple[int, str] | None:
        """The claim nearest a year (the latest when no year is asked).

        Parameters
        ----------
        rec:
            A population record with ``by_year`` and ``value``/``as_of``.
        year:
            The year wanted, or None.

        Returns
        -------
        tuple[int, str] | None
            Population and its year, or None.

        Raises
        ------
        This method does not raise.
        """
        by = {int(y): v for y, v in (rec.get("by_year") or {}).items() if str(y).isdigit()}
        if by:
            y = min(by, key=lambda k: (abs(k - year), -k)) if year else max(by)
            return by[y], str(y)
        if rec.get("value"):
            return int(rec["value"]), str(rec.get("as_of") or "")[:4]
        return None

    def country(self, country: str, year: int | None) -> tuple[int, str, str] | None:
        """A country's population nearest a year.

        Parameters
        ----------
        country:
            Country name.
        year:
            The year of the figure it divides.

        Returns
        -------
        tuple[int, str, str] | None
            Population, its year and its source; None when unknown.

        Raises
        ------
        This method does not raise.
        """
        rec = self.countries.get(country)
        hit = self._nearest(rec, year) if rec else None
        return (hit[0], hit[1], rec["source"]) if hit else None

    def place(self, pid: str, year: int | None) -> tuple[int, str, str] | None:
        """A place's own population nearest a year, only when its Wikipedia page is the row itself.

        Parameters
        ----------
        pid:
            Place id.
        year:
            The year of the figure.

        Returns
        -------
        tuple[int, str, str] | None
            Population, its year and its source; None when unknown or when the page is a town inside the row.

        Raises
        ------
        This method does not raise.
        """
        rec = self.places.get(pid)
        if not rec or not rec.get("value") or not rec.get("covers_row"):
            return None
        hit = self._nearest(rec, year)
        return (hit[0], hit[1], rec["source"]) if hit else None

    def place_gap(self, pid: str) -> str:
        """Why a place has no usable population.

        Parameters
        ----------
        pid:
            Place id.

        Returns
        -------
        str
            A short reason.

        Raises
        ------
        This method does not raise.
        """
        rec = self.places.get(pid) or {}
        if rec.get("value") and not rec.get("covers_row"):
            return f"no population is stored for the row itself ({rec.get('covers_row_note', 'the page is a town inside it')})"
        return "no population is stored for this place"


def year_of(cell: dict[str, Any]) -> int | None:
    """The year a figure refers to.

    Parameters
    ----------
    cell:
        A data cell.

    Returns
    -------
    int | None
        ``year``, else the first four digits of ``as_of``.

    Raises
    ------
    This function does not raise.
    """
    if isinstance(cell.get("year"), int):
        return cell["year"]
    m = re.match(r"(\d{4})", str(cell.get("as_of") or ""))
    return int(m.group(1)) if m else None


def fmt_n(x: float) -> str:
    """A count or population with thousands separators.

    Parameters
    ----------
    x:
        The number.

    Returns
    -------
    str

    Raises
    ------
    This function does not raise.
    """
    return f"{x:,.0f}" if abs(x) >= 10 else f"{x:,.1f}"


def count_from_rate(rate_cell: dict[str, Any] | None, block: dict[str, Any], pid: str,
                    pops: Populations) -> tuple[float | None, str]:
    """A yearly count from a per-100k rate cell.

    Order: the source's own ``count``; the rate × the population the cell says it is per (``population`` or, for a wider
    area, ``unit_population``); the population another cell of the same block and source is per; for a figure of the
    place itself, the rate × the place's population. A suburb's copy of its city's rate has no count of its own.

    Parameters
    ----------
    rate_cell:
        The rate cell, or None.
    block:
        The cells beside it (``city`` in crime), for a shared population.
    pid:
        Place id.
    pops:
        Population denominators.

    Returns
    -------
    tuple[float | None, str]
        The count and the sentence that says how; or None and why there is none.

    Raises
    ------
    This function does not raise.
    """
    if not rate_cell or rate_cell.get("value") is None:
        return None, (rate_cell or {}).get("gap") or "No rate, so no count."
    rate = float(rate_cell["value"])
    if rate_cell.get("copied_from"):
        return None, "The rate is the nearest city's figure; there is no count for this place."
    unit = rate_cell.get("unit")
    if isinstance(rate_cell.get("count"), (int, float)):
        n = float(rate_cell["count"])
        return n, f"{fmt_n(n)}: the source's own count{f' for {unit}' if unit else ''} ({rate_cell.get('as_of') or year_of(rate_cell) or ''})."
    pop = rate_cell.get("population") or rate_cell.get("unit_population")
    where = f" ({unit})" if unit else ""
    if not pop:
        src = rate_cell.get("url") or rate_cell.get("source")
        for other in block.values():
            if isinstance(other, dict) and other is not rate_cell and (other.get("population") or other.get("unit_population")) \
                    and (other.get("url") or other.get("source")) == src and year_of(other) == year_of(rate_cell):
                pop = other.get("population") or other.get("unit_population")
                break
    if pop:
        n = rate * float(pop) / 1e5
        return n, f"≈ {fmt_n(n)}: {rate:g} per 100,000 × {fmt_n(float(pop))} people{where}, the population the rate is per."
    if rate_cell.get("estimate_kind") == "containing_unit":
        return None, f"The rate is for a wider area{where} whose population is not stored."
    hit = pops.place(pid, year_of(rate_cell))
    if not hit:
        return None, f"No count: the source prints only the rate, and {pops.place_gap(pid)}."
    n = rate * hit[0] / 1e5
    return n, (f"≈ {fmt_n(n)}: {rate:g} per 100,000 × {fmt_n(hit[0])} people ({pops.name.get(pid, pid)}, {hit[1]}, "
               f"Wikidata {hit[2]}). The source prints only the rate.")


def rate_from_count(count_cell: dict[str, Any] | None, geo: str | None, pid: str, country: str,
                    pops: Populations, parent: str | None) -> tuple[float | None, str]:
    """Per 100,000 from a count and the area it covers.

    Parameters
    ----------
    count_cell:
        The count cell, or None.
    geo:
        ``country`` or ``city`` (the area the count covers), or None when unknown.
    pid:
        Place id.
    country:
        The place's country.
    pops:
        Population denominators.
    parent:
        For a suburb's copy of its city's count: the city's id.

    Returns
    -------
    tuple[float | None, str]
        The rate and the sentence that says how; or None and why there is none.

    Raises
    ------
    This function does not raise.
    """
    if not count_cell or count_cell.get("value") is None:
        return None, (count_cell or {}).get("gap") or "No count, so no rate."
    n = float(count_cell["value"])
    year = year_of(count_cell)
    if geo == "country":
        hit = pops.country(country, year)
        if not hit:
            return None, f"The count is for {country}, whose population is not stored."
        r = n / hit[0] * 1e5
        return r, (f"{r:.2f}: {fmt_n(n)} for all of {country} ÷ {fmt_n(hit[0])} people ({hit[1]}, Wikidata {hit[2]}) × 100,000. "
                   f"A national figure: the same for every place in {country}.")
    if geo == "city":
        who = parent or pid
        hit = pops.place(who, year)
        if not hit:
            return None, f"The count is for {pops.name.get(who, who)}, and {pops.place_gap(who)}."
        r = n / hit[0] * 1e5
        return r, f"{r:.2f}: {fmt_n(n)} ÷ {fmt_n(hit[0])} people ({pops.name.get(who, who)}, {hit[1]}, Wikidata {hit[2]}) × 100,000."
    return None, "The area this count covers is not stated, so it has no rate."
