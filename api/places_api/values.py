"""Comparable numbers and the views built from them.

Conversion rules, stated once:

- A cell whose key ends in ``_usd`` holds dollars. Its ``currency`` and ``local_value`` only record the local
  amount it was converted from.
- A ``local`` measure (``new_otr_local``, every basket line) holds money in the cell's ``currency`` (a basket line
  without one uses its row's ``currency``). Dollars = value ÷ the locked rate (units per USD).
- A basket line's dollar value is its shelf price. The price paid at the till adds the sales tax where shelf prices
  exclude it (US, Canada); the basket's group totals use the paid price.
- The basket tax D is computed here, from the basket lines and data/tax/basket_rules.json: the tax inside (or added to)
  each line's price × its yearly quantity, summed over the whole basket. It exists only when every line is priced.
- Derived numbers (counts from rates, rates from counts, basket group totals, the basket tax and the tax rates on named
  lines) carry the sentence that says how (``d`` in an entry); see ``derived.py``.
- A figure's scope (``s`` in an entry): ``country`` when it is the same number from the same source for every place of
  its country (or the count is national by its own geography), ``shared`` when two or more places share it.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from collections.abc import Iterable
from typing import Any, NamedTuple
from urllib.parse import urlparse

from .catalog import Measure
from .cells import at, is_cell, walk
from .derived import Populations, TaxRules, count_from_rate, rate_from_count, tax_in_price
from .income.core import Income, compute, gross_local, module
from .store import DOMAINS, Store

GROSS_USD = 180_000.0
FLAT_M2 = 45
BASE = "il-tel-aviv"
SPENDING = ("groceries", "eating_out", "clothes")
ZONE_OF = {
    "Israel": "Israel", "United States": "United States", "Canada": "Canada", "Japan": "Japan",
    "United Kingdom": "UK & Ireland", "Ireland": "UK & Ireland", "Gibraltar": "UK & Ireland",
    "France": "Western Europe", "Belgium": "Western Europe", "Netherlands": "Western Europe", "Luxembourg": "Western Europe",
    "Monaco": "Western Europe", "Germany": "Western Europe", "Switzerland": "Western Europe", "Austria": "Western Europe",
    "Sweden": "Nordics & Baltics", "Denmark": "Nordics & Baltics", "Norway": "Nordics & Baltics", "Finland": "Nordics & Baltics",
    "Estonia": "Nordics & Baltics", "Latvia": "Nordics & Baltics", "Lithuania": "Nordics & Baltics",
    "Spain": "Southern Europe", "Portugal": "Southern Europe", "Italy": "Southern Europe", "Greece": "Southern Europe",
}
ZONES: tuple[str, ...] = ("Israel", "United States", "Canada", "UK & Ireland", "Western Europe", "Nordics & Baltics",
                          "Southern Europe", "Central & Eastern Europe", "Japan")


class BasketLine(NamedTuple):
    """One basket line at one place, at the till.

    Attributes
    ----------
    paid:
        Dollars paid at the till (shelf price, plus the sales tax where shelf prices exclude it); None without a price
        or a tax rule.
    tax:
        Dollars of tax inside (or added to) that payment; None when ``paid`` is None.
    rule:
        The tax on the line (``{"n": name, "r": rate, "i": included in the shelf price, "j": rule id}``), or None.
    """

    paid: float | None
    tax: float | None
    rule: dict[str, Any] | None


class Year(NamedTuple):
    """A year of one part of the basket at one place.

    Attributes
    ----------
    paid:
        Dollars a year at the till; None unless every line of the part is priced and has a tax rule.
    tax:
        Dollars of VAT or sales tax inside that year; None when ``paid`` is None.
    how:
        The sentence that says how the year was made, or which lines are missing.
    q:
        The weakest evidence grade among the lines it uses (``weakest``); None when ``paid`` is None.
    """

    paid: float | None
    tax: float | None
    how: str
    q: str | None = None


def zone_of(country: str) -> str:
    """The display zone of a country.

    Parameters
    ----------
    country:
        Country name as in ``places.json``.

    Returns
    -------
    str
        One of ``ZONES``; unlisted European countries fall in Central & Eastern Europe.

    Raises
    ------
    This function does not raise.
    """
    return ZONE_OF.get(country, "Central & Eastern Europe")


def to_usd(value: float, currency: str | None, rates: dict[str, Any]) -> float | None:
    """Convert a local amount to dollars at the locked rate.

    Parameters
    ----------
    value:
        Amount in ``currency``.
    currency:
        ISO code; None or ``USD`` means dollars.
    rates:
        ``fx/policy.json`` rates: units of currency per USD (a number, or a dict with ``rate``).

    Returns
    -------
    float | None
        Dollars, or None when the currency has no locked rate.

    Raises
    ------
    This function does not raise.
    """
    cur = (currency or "USD").upper()
    if cur == "USD":
        return float(value)
    r = rates.get(cur)
    if isinstance(r, dict):
        r = r.get("rate") or r.get("value")
    return float(value) / float(r) if r else None


def estimate_kind(cell: dict[str, Any] | None) -> str | None:
    """Classify a cell's estimate status.

    Parameters
    ----------
    cell:
        A data cell or None.

    Returns
    -------
    str | None
        The cell's ``estimate_kind`` (one of ``cells.ESTIMATE_KINDS``), ``source`` when only the publisher marks the
        figure as an estimate, or None for a measured value or a gap.

    Raises
    ------
    This function does not raise.
    """
    if not is_cell(cell) or cell.get("value") is None:
        return None
    if cell.get("estimate_kind"):
        return str(cell["estimate_kind"])
    return "source" if cell.get("estimate") else None


def grade(cell: dict[str, Any] | None, kind: str | None) -> str:
    """How strong the evidence behind a value is: ``strong``, ``fair`` or ``weak``.

    - ``weak``: any estimate kind (a suburb's nearest-city figure, a wider area, an assumed size or weight, a built or
      route-page itinerary, a portal average), or a price from a single venue;
    - ``fair``: a price from two venues, or a figure its publisher marks as an estimate;
    - ``strong``: everything else: a measured value from a named source, an official average, or three or more venues.

    The site's "strong evidence only" switch treats weak values as gaps.

    Parameters
    ----------
    cell:
        The value's cell.
    kind:
        Its estimate kind (``estimate_kind``), or None.

    Returns
    -------
    str
        ``strong``, ``fair`` or ``weak``.

    Raises
    ------
    This function does not raise.
    """
    if kind and kind != "source":
        return "weak"
    venues = len((cell or {}).get("venues") or [])
    if venues == 1 or (cell or {}).get("price_kind") == "venue_single":
        return "weak"
    if venues == 2 or kind == "source":
        return "fair"
    return "strong"


GRADES = ("weak", "fair", "strong")


def weakest(grades: Iterable[str | None]) -> str | None:
    """The weakest of several evidence grades: a number computed from inputs is only as strong as its weakest input.

    Parameters
    ----------
    grades:
        Grades (``GRADES``); None entries (inputs with no grade, such as a tax rate from the law) are skipped.

    Returns
    -------
    str | None
        The weakest grade, or None when no input has one.

    Raises
    ------
    This function does not raise.
    """
    found = [g for g in grades if g]
    return min(found, key=GRADES.index) if found else None


_SENTENCE = re.compile(r"(?<=[.;])\s")


def short_gap(gap: Any) -> str:
    """The first sentence of a gap reason, at most 140 characters.

    Parameters
    ----------
    gap:
        The cell's ``gap`` text.

    Returns
    -------
    str
        A short reason; ``no value`` when the gap is empty.

    Raises
    ------
    This function does not raise.
    """
    if not gap:
        return "no value"
    s = re.sub(r"\s+", " ", str(gap)).strip()
    first = _SENTENCE.split(s, maxsplit=1)[0]
    return first if len(first) <= 140 else first[:138] + "…"


class Values:
    """Comparable numbers for every measure and place, computed from one ``Store``.

    Parameters
    ----------
    store:
        The data reader.
    measures:
        The catalog.
    """

    def __init__(self, store: Store, measures: list[Measure], salary: float = GROSS_USD) -> None:
        """Bind the store, the catalog and the gross salary.

        Parameters
        ----------
        store, measures:
            As in the class docstring.
        salary:
            The gross yearly salary in dollars that the income law, the shares of gross and the money view use.

        Returns
        -------
        None

        Raises
        ------
        This constructor does not raise.
        """
        self.store = store
        self.measures = measures
        self.salary = float(salary)
        self.by_id = {m.id: m for m in measures}
        # One snapshot per computation: every cell read below uses these, not the store.
        self.rows = {d: store.domain(d) for d in DOMAINS}
        self.rates = store.fx()["rates"]
        self.places = store.places()
        self.place = {p["id"]: p for p in self.places}
        self.skus = store.basket()
        self.tax = TaxRules(store.tax_rules(), self.places)
        self.pops = Populations(store.populations(), self.places)
        self._derived: dict[tuple[str, str], tuple[float | None, str]] = {}
        self._lines: dict[tuple[str, str], BasketLine] = {}
        self._years: dict[tuple[str, str], Year] = {}
        self._income: dict[str, Income | None] = {}
        self._org_geo: dict[str, str | None] | None = None

    def cell(self, m: Measure, pid: str) -> dict[str, Any] | None:
        """The raw cell a measure reads for a place.

        Parameters
        ----------
        m:
            The measure.
        pid:
            Place id.

        Returns
        -------
        dict | None
            The cell, or None when the field does not exist for that row.

        Raises
        ------
        This method does not raise.
        """
        c = at(self.rows[m.domain].get(pid), m.path)
        return c if is_cell(c) else None

    def local_currency(self, m: Measure, pid: str, c: dict[str, Any]) -> str:
        """The currency a local-money cell is stated in.

        Parameters
        ----------
        m, pid, c:
            Measure, place id and its cell.

        Returns
        -------
        str
            The cell's ``currency``, else the row's (basket), else ``USD``.

        Raises
        ------
        This method does not raise.
        """
        if c.get("currency"):
            return str(c["currency"]).upper()
        row = self.rows[m.domain].get(pid) or {}
        return str(row.get("currency") or "USD").upper()

    def number(self, m: Measure, pid: str, rates: dict[str, Any]) -> float | None:
        """The comparable number for one measure and place.

        Parameters
        ----------
        m, pid:
            Measure and place id.
        rates:
            Locked FX rates.

        Returns
        -------
        float | None
            Dollars for money, the value × ``scale`` otherwise; None when there is no numeric value.

        Raises
        ------
        This method does not raise.
        """
        if self.computed(m, pid):
            return self.derived(m, pid)[0]
        c = self.cell(m, pid)
        if not c:
            return None
        v = c.get("value")
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return None
        if m.money == "local":
            v = to_usd(v, self.local_currency(m, pid, c), rates)
            if v is None:
                return None
        if m.derive == "flat45":
            return round(float(v) * FLAT_M2, 2)
        return float(v) * m.scale

    def entry(self, m: Measure, pid: str, rates: dict[str, Any]) -> dict[str, Any]:
        """One measure for one place, as the compact JSON the board uses.

        Parameters
        ----------
        m, pid, rates:
            Measure, place id, FX rates.

        Returns
        -------
        dict
            ``{"v": number|None, "e": estimate kind|None, "f": the nearest city a suburb takes the figure from|None,
            "q": evidence grade (``grade``), "nv": number of venues behind a venue median|None,
            "g": short gap|None, "l": [local value, currency]|None}``, omitting empty keys. A computed measure (a
            basket total, the basket tax, a tax rate) has no grade.

        Raises
        ------
        This method does not raise.
        """
        if self.computed(m, pid):
            v, why = self.derived(m, pid)
            if v is None:
                return {"g": why if len(why) <= 240 else why[:238] + "…"}
            out: dict[str, Any] = {"v": round(v, 4), "d": why}
            q = self.computed_grade(m, pid)
            if q:
                out["q"] = q
            law = self.law_local(m, pid)
            if law is not None:
                out["l"] = law
            return out
        c = self.cell(m, pid)
        out = {}
        v = self.number(m, pid, rates)
        if v is not None:
            out["v"] = round(v, 4)
            ek = estimate_kind(c)
            if ek:
                out["e"] = ek
            if c is not None and c.get("copied_from"):
                out["f"] = c["copied_from"]
            if c is not None:
                out["q"] = grade(c, ek)
                if c.get("venues"):
                    out["nv"] = len(c["venues"])
            if m.money == "local" and c is not None:
                cur = self.local_currency(m, pid, c)
                if cur != "USD":
                    out["l"] = [c["value"], cur]
            elif m.money == "usd" and c is not None and c.get("local_value") is not None and c.get("currency") not in (None, "USD"):
                out["l"] = [c["local_value"], c["currency"]]
        else:
            out["g"] = short_gap(c.get("gap") if c else "This field does not exist for this row.")
        return out

    def computed(self, m: Measure, pid: str) -> bool:
        """True when a measure's number is computed for this place, False when it is read from the place's cell.

        A ``law:<layer>`` measure is computed unless the country's law module does not compute that layer (a flat health
        premium), which is the place's cell at any salary. Every other derived measure is computed, except ``flat45``,
        which scales the rent cell.

        Parameters
        ----------
        m, pid:
            Measure and place id.

        Returns
        -------
        bool

        Raises
        ------
        This method does not raise.
        """
        if not m.derive or m.derive == "flat45":
            return False
        kind, _, layer = m.derive.partition(":")
        if kind != "law":
            return True
        inc = self.income(pid)
        return inc is None or layer in inc.layers

    def computed_grade(self, m: Measure, pid: str) -> str | None:
        """The evidence grade of a computed number: the weakest grade of the cells it is computed from.

        A basket year or the tax inside it (``group:``, ``tax:``) takes the weakest of its lines; a share of gross
        (``share:``) takes its measure's grade. The income law in code, tax rates from the rules and counts have no
        grade: they are not read from a priced or estimated cell.

        Parameters
        ----------
        m, pid:
            A computed measure and place id.

        Returns
        -------
        str | None

        Raises
        ------
        This method does not raise.
        """
        kind, _, arg = (m.derive or "").partition(":")
        if kind in ("group", "tax"):
            return self.year(pid, arg).q
        if kind == "share":
            return self.entry(self.by_id[arg], pid, self.rates).get("q")
        return None

    def income(self, pid: str) -> Income | None:
        """What the law takes from the salary at one place (memoised), or None when its country is not encoded.

        Parameters
        ----------
        pid:
            Place id.

        Returns
        -------
        Income | None

        Raises
        ------
        KeyError
            The country's law file lacks a field its module needs.
        """
        if pid not in self._income:
            law = self.store.law(pid.split("-")[0])
            if law is None or module(pid) is None:
                self._income[pid] = None
            else:
                self._income[pid] = compute(pid, gross_local(self.salary, law["currency"], self.rates), law)
        return self._income[pid]

    def law_local(self, m: Measure, pid: str) -> list[Any] | None:
        """A law layer's amount in the country's currency, for the entry's ``l``.

        Parameters
        ----------
        m, pid:
            Measure and place id.

        Returns
        -------
        list | None
            ``[amount, currency]`` for a ``law:<layer>`` measure the place's law computes in a currency other than USD,
            else None.

        Raises
        ------
        This method does not raise.
        """
        kind, _, layer = (m.derive or "").partition(":")
        inc = self.income(pid) if kind == "law" else None
        if inc is None or layer not in inc.layers or inc.currency == "USD":
            return None
        return [round(inc.total(layer), 2), inc.currency]

    def derived(self, m: Measure, pid: str) -> tuple[float | None, str]:
        """A derived number and the sentence that says how it was made (memoised).

        Parameters
        ----------
        m:
            A measure with ``derive`` set to ``count``, ``per100k``, ``group:<part>`` (a year of that part of the basket
            at the till), ``tax:<part>`` (the VAT or sales tax inside that year), ``rule:<line id>`` (the tax rate on
            that basket line) or ``rule:standard``, ``law:<layer>`` (a layer of the income law at the salary) or
            ``share:<measure id>`` (that measure as a percent of the gross salary).
        pid:
            Place id.

        Returns
        -------
        tuple[float | None, str]
            The number (None when it cannot be made) and the sentence.

        Raises
        ------
        ValueError
            An unknown ``derive``.
        """
        key = (m.id, pid)
        if key in self._derived:
            return self._derived[key]
        kind, _, arg = (m.derive or "").partition(":")
        if kind == "count":
            block = at(self.rows[m.domain].get(pid), m.path[:-1]) or {}
            out = count_from_rate(self.cell(m, pid), block, pid, self.pops)
        elif kind == "per100k":
            c = self.cell(m, pid)
            parent = str(c["copied_from"]) if c and c.get("copied_from") else None
            out = rate_from_count(c, self.count_geo(m, parent or pid), pid, self.place[pid]["country"], self.pops, parent)
        elif kind == "group":
            y = self.year(pid, arg)
            out = (y.paid, y.how)
        elif kind == "tax":
            y = self.year(pid, arg)
            out = (round(y.tax, 2) if y.tax is not None else None,
                   y.how if y.tax is None else f"${y.tax:,.0f} of VAT or sales tax inside {y.how[y.how.index(':') + 2:]}")
        elif kind == "law":
            inc = self.income(pid)
            if inc is None:
                out = (None, f"The income law of {self.place[pid]['country']} is not encoded.")
            else:
                out = (round(float(to_usd(inc.total(arg), inc.currency, self.rates)), 2), inc.how(arg))
        elif kind == "share":
            base = self.by_id[arg]
            amount = self.number(base, pid, self.rates)
            if amount is None:
                out = (None, self.entry(base, pid, self.rates).get("g", "no value"))
            else:
                out = (round(amount / self.salary * 100, 2), f"${amount:,.0f} ÷ ${self.salary:,.0f} gross.")
        elif kind == "rule":
            out = self.rule_rate(pid, arg)
        else:
            raise ValueError(f"unknown derive {m.derive!r}")
        self._derived[key] = out
        return out

    def rule_rate(self, pid: str, line: str) -> tuple[float | None, str]:
        """The tax rate a place's basket rule applies to one line, as a percent.

        Parameters
        ----------
        pid:
            Place id.
        line:
            A basket line id, or ``standard`` for the rule's standard rate.

        Returns
        -------
        tuple[float | None, str]
            The rate in percent (None without a rule, or for a clothes threshold rule without the item's price) and the
            sentence that names the rule and the line.

        Raises
        ------
        This method does not raise.
        """
        j = self.tax.rule.get(pid)
        if not j:
            return None, "No basket tax rule for this place."
        if line == "standard":
            r = self.tax.standard(pid)
            return (None, f"Rule {j['id']} has no standard rate.") if r is None else (round(r * 100, 4), f"Rule {j['id']}: standard rate.")
        sku = next(s for s in self.skus if s["id"] == line)
        rule = self.line(pid, sku).rule
        if rule is None:
            why = "its price is not known (the rate depends on it)" if sku["cat"] == "clothes" else "the rule has no rate for it"
            return None, f"Rule {j['id']}: no rate for {sku['name'].split(',')[0]}; {why}."
        return round(rule["r"] * 100, 4), f"Rule {j['id']}: the rate on {sku['name'].split(',')[0]}."

    def count_geo(self, m: Measure, pid: str) -> str | None:
        """The area an anti-Jewish crime count covers: ``country``, ``city``, or None when not stated.

        Police counts carry it in ``police_geo``. A community organisation's count is national when every place of the
        country holds the same count from the same source (or the country has one place and the note names the
        country, not the place), and the place's own when the note names the place and the counts differ across the
        country.

        Parameters
        ----------
        m:
            An antisemitism count measure.
        pid:
            Place id (the city, for a suburb's copy).

        Returns
        -------
        str | None

        Raises
        ------
        This method does not raise.
        """
        row = self.rows["antisemitism"].get(pid) or {}
        if m.path[0] in ("police_incidents", "police_violent"):
            g = row.get("police_geo")
            g = g.get("value") if isinstance(g, dict) else g
            return str(g) if g else None
        if self._org_geo is None:
            self._org_geo = self._org_geography()
        return self._org_geo.get(pid)

    def _org_geography(self) -> dict[str, str | None]:
        """The area of every place's community-organisation count (see ``count_geo``).

        Returns
        -------
        dict[str, str | None]
            Place id to ``country``, ``city`` or None.

        Raises
        ------
        This method does not raise.
        """
        out: dict[str, str | None] = {}
        by_country: dict[str, list[tuple[str, Any, str]]] = defaultdict(list)
        for p in self.places:
            c = (self.rows["antisemitism"].get(p["id"]) or {}).get("org_incidents")
            if is_cell(c) and c.get("value") is not None and not c.get("copied_from"):
                by_country[p["country"]].append((p["id"], c["value"], _src_key(c)))
        for country, items in by_country.items():
            keys = {(v, k) for _, v, k in items}
            cities = sum(1 for p in self.places if p["country"] == country and p["kind"] == "city")
            for pid, _, _ in items:
                c = self.rows["antisemitism"][pid]["org_incidents"]
                text = f"{c.get('note') or ''} {c.get('citation') or ''}"
                name = self.place[pid]["name"].split(",")[0].split("/")[0].strip()
                if len(items) >= 2 and len(keys) == 1:
                    out[pid] = "country"
                elif cities <= 1 and country in text and name not in text:
                    out[pid] = "country"
                elif name in text and len(keys) > 1:
                    out[pid] = "city"
                else:
                    out[pid] = None
        return out

    def line(self, pid: str, sku: dict[str, Any]) -> BasketLine:
        """One basket line at the till: dollars paid, the tax inside them, and the rule (memoised).

        A clothes line's rate can depend on its price (threshold rules), so the rule is looked up with the shelf price
        in dollars; without a price, a non-clothes line still gets its rule.

        Parameters
        ----------
        pid:
            Place id.
        sku:
            The basket line (``id``, ``cat``).

        Returns
        -------
        BasketLine
            ``paid`` and ``tax`` in dollars (None without a price or a rule) and ``rule``.

        Raises
        ------
        This method does not raise.
        """
        key = (pid, sku["id"])
        if key in self._lines:
            return self._lines[key]
        m = self.by_id[f"sku_{sku['id']}"]
        shelf = self.number(m, pid, self.rates)
        c = self.cell(m, pid) or {}
        rule = None
        if shelf is not None or sku["cat"] != "clothes":
            rule = self.tax.line(pid, sku, shelf if shelf is not None else 0.0, c)
        out = BasketLine(None, None, rule)
        if shelf is not None and rule is not None:
            tax = tax_in_price(shelf, rule["r"], rule["i"])
            out = BasketLine(shelf if rule["i"] else shelf + tax, tax, rule)
        self._lines[key] = out
        return out

    def year(self, pid: str, part: str) -> Year:
        """A year of one part of the basket at the till, and the tax inside it (memoised).

        Every line of the part must be priced and have a tax rule. The UNIQLO tee is left out where the place has no
        UNIQLO (its cell's ``gap_kind`` is ``no_store``).

        Parameters
        ----------
        pid:
            Place id.
        part:
            ``food``, ``restaurant``, ``clothes`` or ``all``.

        Returns
        -------
        Year
            Dollars paid a year, dollars of tax inside them, and how; or None for both and which lines are missing.

        Raises
        ------
        This method does not raise.
        """
        key = (pid, part)
        if key in self._years:
            return self._years[key]
        lines = [s for s in self.skus if part == "all" or s["group"] == part]
        paid, tax, missing, skipped, added, grades = 0.0, 0.0, [], [], 0, []
        for s in lines:
            ln = self.line(pid, s)
            c = self.cell(self.by_id[f"sku_{s['id']}"], pid) or {}
            if ln.paid is None:
                if s["id"] == "uniqlo_tee" and c.get("gap_kind") == "no_store":
                    skipped.append(s["id"])
                    continue
                label = s["name"].split(",")[0].split(" (")[0]
                missing.append(label if c.get("value") is None else f"{label} (no tax rule)")
                continue
            paid += ln.paid * s["qty"]
            tax += (ln.tax or 0.0) * s["qty"]
            grades.append(grade(c, estimate_kind(c)))
            if ln.rule and not ln.rule["i"] and ln.rule["r"]:
                added += 1
        if missing:
            out = Year(None, None, f"{len(lines) - len(missing) - len(skipped)} of {len(lines)} lines priced; missing: "
                                   f"{', '.join(missing)}.")
        else:
            how = f"{len(lines) - len(skipped)} lines × their yearly quantities at the till"
            how += f"; sales tax added to {added} shelf prices" if added else "; the shelf prices include the tax"
            if skipped:
                how += "; the UNIQLO tee is left out (no UNIQLO here)"
            out = Year(round(paid, 2), tax, f"${paid:,.0f} a year: {how}.", weakest(grades))
        self._years[key] = out
        return out

    def scopes(self, entries: dict[str, dict[str, dict[str, Any]]]) -> None:
        """Mark each value's scope in place: ``country`` or ``shared`` (see the module docstring).

        A suburb's copy of its city's figure takes the city's national scope.

        Parameters
        ----------
        entries:
            ``matrix()``'s entries, updated in place with ``s``.

        Returns
        -------
        None

        Raises
        ------
        This method does not raise.
        """
        for m in self.measures:
            if m.domain == "antisemitism":
                self._antisem_scopes(m, entries)
                continue
            if m.derive and m.derive.startswith("rule:"):
                self._rule_scopes(m, entries)
                continue
            if m.derive and m.derive != "flat45":
                continue
            groups: dict[tuple[str, float, str], list[str]] = defaultdict(list)
            copies: list[tuple[str, str]] = []
            valued: Counter[str] = Counter()
            valued_cities: Counter[str] = Counter()
            for p in self.places:
                e = entries[p["id"]][m.id]
                c = self.cell(m, p["id"])
                if "v" not in e or c is None:
                    continue
                if c.get("copied_from"):
                    copies.append((p["id"], str(c["copied_from"])))
                    continue
                valued[p["country"]] += 1
                valued_cities[p["country"]] += p["kind"] == "city"
                groups[(p["country"], round(e["v"], 6), _src_key(c))].append(p["id"])
            for (country, _, _), ids in groups.items():
                if len(ids) < 2:
                    continue
                cities = sum(1 for i in ids if self.place[i]["kind"] == "city")
                national = len(ids) == valued[country] or (valued_cities[country] >= 2 and cities == valued_cities[country])
                for i in ids:
                    entries[i][m.id]["s"] = ({"k": "country", "c": country, "n": len(ids)} if national
                                             else {"k": "shared", "n": len(ids), "w": [x for x in ids if x != i][:12]})
            for pid, src in copies:
                sc = entries.get(src, {}).get(m.id, {}).get("s")
                if sc and sc["k"] == "country":
                    entries[pid][m.id]["s"] = sc

    def _rule_scopes(self, m: Measure, entries: dict[str, dict[str, dict[str, Any]]]) -> None:
        """Scope for a tax-rate measure, from the rules themselves: the places one rule applies to share its rate.

        A rule that covers every place of its country (with a value for the measure) is national (``country``); a rule
        that covers two or more places is ``shared`` among them.

        Parameters
        ----------
        m:
            A measure whose ``derive`` is ``rule:<line>`` or ``rule:standard``.
        entries:
            ``matrix()``'s entries, updated in place with ``s``.

        Returns
        -------
        None

        Raises
        ------
        This method does not raise.
        """
        valued = [p for p in self.places if "v" in entries[p["id"]][m.id]]
        per_country = Counter(p["country"] for p in valued)
        by_rule: dict[str, list[str]] = defaultdict(list)
        for p in valued:
            by_rule[self.tax.rule[p["id"]]["id"]].append(p["id"])
        for ids in by_rule.values():
            if len(ids) < 2:
                continue
            countries = {self.place[i]["country"] for i in ids}
            country = next(iter(countries))
            national = len(countries) == 1 and len(ids) == per_country[country]
            for i in ids:
                entries[i][m.id]["s"] = ({"k": "country", "c": country, "n": len(ids)} if national
                                         else {"k": "shared", "n": len(ids), "w": [x for x in ids if x != i][:12]})

    def _antisem_scopes(self, m: Measure, entries: dict[str, dict[str, dict[str, Any]]]) -> None:
        """National scope for antisemitism figures whose count covers the whole country.

        Parameters
        ----------
        m:
            An antisemitism measure (a count or its rate).
        entries:
            ``matrix()``'s entries, updated in place.

        Returns
        -------
        None

        Raises
        ------
        This method does not raise.
        """
        national: dict[str, str] = {}
        for p in self.places:
            c = self.cell(m, p["id"])
            if "v" not in entries[p["id"]][m.id] or c is None:
                continue
            src = str(c["copied_from"]) if c.get("copied_from") else p["id"]
            if self.count_geo(m, src) == "country":
                national[p["id"]] = p["country"]
        per_country = Counter(national.values())
        for pid, country in national.items():
            entries[pid][m.id]["s"] = {"k": "country", "c": country, "n": per_country[country]}

    def matrix(self) -> dict[str, dict[str, dict[str, Any]]]:
        """Every measure for every place.

        Returns
        -------
        dict
            ``{place_id: {measure_id: entry}}``.

        Raises
        ------
        This method does not raise.
        """
        out = {p["id"]: {m.id: self.entry(m, p["id"], self.rates) for m in self.measures} for p in self.places}
        self.scopes(out)
        return out

    def money(self) -> dict[str, dict[str, Any]]:
        """A year at the gross salary per place: what the law and the class flat take, and what the basket costs.

        Returns
        -------
        dict
            ``{place_id: {"gross", "parts": {A, B, E, D, health, health_other, rent, groceries, eating_out, clothes},
            "grades": {part: evidence grade}, "left", "missing": [...]}}``; ``grades`` lists only parts that have a
            grade (``grade``, ``computed_grade``). ``rent`` is the 45 m² flat for 12 months; ``groceries``, ``eating_out`` and
            ``clothes`` are a year of that part of the basket at the till (``SPENDING``, optional on the site).
            ``left`` subtracts the parts that are not spending and have a value; ``missing`` names those parts
            without a value (``health_other`` may be absent by law).

        Raises
        ------
        This method does not raise.
        """
        rates = self.rates
        parts = {"A": "A_usd", "B": "B_usd", "E": "E_usd", "D": "D_usd", "health": "health_pub", "health_other": "health_other",
                 "groceries": "basket_food", "eating_out": "basket_restaurant", "clothes": "basket_clothes"}
        out: dict[str, dict[str, Any]] = {}
        for p in self.places:
            pid = p["id"]
            entries = {k: self.entry(self.by_id[mid], pid, rates) for k, mid in {**parts, "rent": "flat45"}.items()}
            vals: dict[str, float | None] = {k: self.number(self.by_id[mid], pid, rates) for k, mid in parts.items()}
            flat = self.number(self.by_id["flat45"], pid, rates)
            vals["rent"] = round(flat * 12, 2) if flat is not None else None
            grades = {k: e["q"] for k, e in entries.items() if e.get("q")}
            core = {k: v for k, v in vals.items() if k not in SPENDING}
            missing = [k for k, v in vals.items() if v is None and k != "health_other"]
            out[pid] = {"gross": self.salary, "parts": vals, "grades": grades, "left": round(self.salary - sum(v for v in core.values() if v), 2),
                        "missing": missing}
        return out

    def basket(self) -> dict[str, Any]:
        """The 44 lines for every place: local price, currency, dollars, estimate kind or gap.

        Returns
        -------
        dict
            ``{"skus": [...], "rows": {place_id: {sku_id: entry}}}`` with entries as in ``entry`` plus ``p`` (dollars
            paid at the till) and ``t`` (the tax: name, rate, whether the shelf price includes it, rule id).

        Raises
        ------
        This method does not raise.
        """
        rates = self.rates
        rows: dict[str, dict[str, Any]] = {}
        for p in self.places:
            row = {}
            for s in self.skus:
                e = self.entry(self.by_id[f"sku_{s['id']}"], p["id"], rates)
                ln = self.line(p["id"], s)
                if ln.rule:
                    e["t"] = ln.rule
                if ln.paid is not None:
                    e["p"] = round(ln.paid, 4)
                row[s["id"]] = e
            rows[p["id"]] = row
        return {"skus": self.skus, "rows": rows}

    def coverage(self) -> dict[str, Any]:
        """What is filled, estimated and missing, and why.

        Returns
        -------
        dict
            ``domains``: per topic, counts of sourced values, estimates by kind and gaps (cities and suburbs);
            ``measures``: per measure, values, estimates by kind, gaps and the gap reasons with their places;
            ``publishers``: source hosts with the number of cells they back.

        Raises
        ------
        This method does not raise.
        """
        places = self.places
        kind_of = {p["id"]: p["kind"] for p in places}
        domains: dict[str, Any] = {}
        hosts: Counter[str] = Counter()
        for d in DOMAINS:
            stats = {"city": Counter(), "suburb": Counter()}
            for pid, row in self.rows[d].items():
                k = "city" if kind_of.get(pid) == "city" else "suburb"
                for _, c in walk(row):
                    if c.get("value") is None:
                        stats[k]["gap"] += 1
                    else:
                        stats[k]["value"] += 1
                        ek = estimate_kind(c)
                        if ek and ek != "source":
                            stats[k]["est:" + ek] += 1
                        host = _host(c.get("source") or c.get("url"))
                        if host:
                            hosts[host] += 1
            domains[d] = {k: dict(v) for k, v in stats.items()}
        rates = self.rates
        measures: dict[str, Any] = {}
        for m in self.measures:
            vals, est, reasons = 0, Counter(), defaultdict(list)
            for p in places:
                e = self.entry(m, p["id"], rates)
                if "v" in e:
                    vals += 1
                    if e.get("e") and e["e"] != "source":
                        est[e["e"]] += 1
                else:
                    reasons[e["g"]].append(p["id"])
            measures[m.id] = {"values": vals, "estimates": dict(est), "gaps": sum(len(v) for v in reasons.values()),
                              "reasons": sorted(([r, ids] for r, ids in reasons.items()), key=lambda x: -len(x[1]))}
        return {"domains": domains, "measures": measures, "publishers": hosts.most_common(80)}


def _host(src: Any) -> str | None:
    """The host of a source URL, without ``www.``.

    Parameters
    ----------
    src:
        A source string or None.

    Returns
    -------
    str | None
        The host, or None when the source is not an http(s) URL.

    Raises
    ------
    This function does not raise.
    """
    if not isinstance(src, str) or not src.startswith("http"):
        return None
    host = urlparse(src).netloc.lower()
    return host[4:] if host.startswith("www.") else host or None


def _src_key(c: dict[str, Any]) -> str:
    """The source a cell's value was read from: its ``source``, else its ``url``.

    Parameters
    ----------
    c:
        A data cell.

    Returns
    -------
    str
        The source, or an empty string when the cell names none.

    Raises
    ------
    This function does not raise.
    """
    return str(c.get("source") or c.get("url") or "")
