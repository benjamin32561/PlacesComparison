"""The income-law engine: what the law takes from one salary, for one place.

Each country is a module of this package named by the place-id prefix (``uk.py`` for ``uk-london``). A country module
holds the law's logic; the numbers (rates, bands, thresholds, ceilings) live in ``data/law/<prefix>.json`` by tax year,
with any per-place parameters (a US state and city, a Swiss canton and commune multiplier, a Scottish row).

A country module defines:

- ``LAYERS``: the layers it computes, a subset of ``("A", "B", "health")``:
  ``A`` income tax plus employee social contributions plus any city wage tax; ``B`` the legal minimum the employee pays
  into their own named fund; ``health`` a health payment the law sets as a share of pay. A layer a module does not
  compute (a flat health premium, a renter levy) stays a data cell.
- ``compute(gross, year, place) -> list[Line]``: the lines for a gross salary in the country's currency, given the
  year's table (``law["years"][law["year"]]``) and the place's parameters (``law["places"].get(pid, {})``).

The person is the project's single earner: single, age 27, no children, an employee for the whole year.

A module returns the law's lines as they are, refundable credits and cash supplements as negative lines included;
``compute`` then keeps each layer at zero or above (``floored``): what a refundable credit pays beyond what the law
takes is a benefit, not tax, and benefits are out of scope.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from types import ModuleType
from typing import Any, Literal

Layer = Literal["A", "B", "health"]
LAYERS: tuple[Layer, ...] = ("A", "B", "health")


@dataclass(frozen=True)
class Line:
    """One amount the law takes, as the law names it.

    Attributes
    ----------
    layer:
        ``A``, ``B`` or ``health``.
    label:
        The law's own name for it ("Income tax (England)", "Class 1 employee National Insurance").
    amount:
        The yearly amount in the country's currency.
    source:
        The official page or statute the rates come from.
    """

    layer: Layer
    label: str
    amount: float
    source: str


@dataclass(frozen=True)
class Income:
    """What the law takes from one salary at one place.

    Attributes
    ----------
    currency:
        The country's currency.
    gross:
        The gross salary in that currency.
    layers:
        The layers the country's law module computes.
    lines:
        Every amount, in the order the module returns them.
    year:
        The tax year of the rates.
    """

    currency: str
    gross: float
    layers: tuple[Layer, ...]
    lines: tuple[Line, ...] = field(default_factory=tuple)
    year: str = ""

    def total(self, layer: Layer) -> float:
        """The sum of one layer's lines, in the country's currency.

        Parameters
        ----------
        layer:
            ``A``, ``B`` or ``health``.

        Returns
        -------
        float

        Raises
        ------
        This method does not raise.
        """
        return sum(ln.amount for ln in self.lines if ln.layer == layer)

    def how(self, layer: Layer) -> str:
        """The sentence that says how a layer was computed: each line with its amount.

        Parameters
        ----------
        layer:
            ``A``, ``B`` or ``health``.

        Returns
        -------
        str
            For example "Income tax (England) GBP 48,539.47 + Class 1 employee National Insurance GBP 4,781.11, on a gross
            of GBP 138,525.48 (2026 rates)."

        Raises
        ------
        This method does not raise.
        """
        parts = [f"{ln.label} {self.currency} {ln.amount:,.2f}" for ln in self.lines if ln.layer == layer]
        body = " + ".join(parts) if parts else f"{self.currency} 0 (the law takes nothing in this layer)"
        return f"{body}, on a gross of {self.currency} {self.gross:,.2f} ({self.year} rates)."


def bands(amount: float, table: list[list[float | None]]) -> float:
    """Tax on an amount under progressive bands.

    Parameters
    ----------
    amount:
        The taxable amount.
    table:
        ``[[upper, rate], ...]`` in rising order; each band runs from the previous upper limit to its own, and the last
        band's upper limit is None (no limit). Rates are fractions.

    Returns
    -------
    float
        The tax.

    Raises
    ------
    ValueError
        The bands are not in rising order.
    """
    tax, lower = 0.0, 0.0
    for upper, rate in table:
        if upper is not None and upper < lower:
            raise ValueError(f"bands not rising at {upper}")
        top = amount if upper is None else min(amount, float(upper))
        if top > lower:
            tax += (top - lower) * float(rate)
        if upper is None or amount <= float(upper):
            break
        lower = float(upper)
    return tax


def between(amount: float, rate: float, lower: float = 0.0, upper: float | None = None) -> float:
    """A flat rate on the part of an amount between two limits (a contribution with a floor and a ceiling).

    Parameters
    ----------
    amount:
        The pay.
    rate:
        The rate as a fraction.
    lower:
        Pay below this is not charged.
    upper:
        Pay above this is not charged; None for no ceiling.

    Returns
    -------
    float
        ``rate × (min(amount, upper) − lower)``, never below zero.

    Raises
    ------
    This function does not raise.
    """
    top = amount if upper is None else min(amount, upper)
    return max(0.0, top - lower) * rate


def module(pid: str) -> ModuleType | None:
    """The law module of a place's country, by the place-id prefix.

    Parameters
    ----------
    pid:
        Place id such as ``uk-london``.

    Returns
    -------
    ModuleType | None
        ``places_api.income.<prefix>``, or None when that country's law is not encoded.

    Raises
    ------
    This function does not raise; an import error inside an existing module propagates.
    """
    name = f"{__package__}.{pid.split('-')[0]}"
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name == name:
            return None
        raise


FLOOR_LABEL = "Refundable credits beyond what the law takes, left out (a benefit, not tax)"


def floored(lines: list[Line]) -> list[Line]:
    """The lines with each layer kept at zero or above.

    Parameters
    ----------
    lines:
        A module's lines, refundable credits as negative amounts.

    Returns
    -------
    list[Line]
        The same lines, plus one line per layer whose total is below zero that brings it back to zero
        (``FLOOR_LABEL``), so the evidence sentence shows the credit and what was left out.

    Raises
    ------
    This function does not raise.
    """
    out = list(lines)
    for layer in LAYERS:
        total = sum(ln.amount for ln in lines if ln.layer == layer)
        if total < 0:
            out.append(Line(layer, FLOOR_LABEL, -total, "The project's scope: tax and compulsory contributions, not benefits."))
    return out


def gross_local(salary_usd: float, currency: str, rates: dict[str, Any]) -> float:
    """A dollar salary in a country's currency at the locked rate.

    Parameters
    ----------
    salary_usd:
        Gross yearly salary in dollars.
    currency:
        The country's ISO currency code.
    rates:
        The locked FX rates (units of currency per USD; a number or ``{"rate": ...}``).

    Returns
    -------
    float

    Raises
    ------
    KeyError
        The currency has no locked rate.
    """
    if currency == "USD":
        return float(salary_usd)
    rate = rates[currency]
    return salary_usd * float(rate["rate"] if isinstance(rate, dict) else rate)


def compute(pid: str, gross: float, law: dict[str, Any]) -> Income:
    """What the law takes from a gross salary at one place.

    Parameters
    ----------
    pid:
        Place id.
    gross:
        Gross yearly salary in the country's currency (``gross_local`` converts a dollar salary).
    law:
        The country's law file (``data/law/<prefix>.json``): ``currency``, ``year``, ``years``, ``places``.

    Returns
    -------
    Income

    Raises
    ------
    LookupError
        The country's law is not encoded.
    KeyError
        The law file has no table for its year, or lacks a field the law needs.
    """
    mod = module(pid)
    if mod is None:
        raise LookupError(f"no income law for {pid}")
    year = law["year"]
    lines = floored(mod.compute(gross, law["years"][year], law["places"].get(pid, {})))
    return Income(currency=law["currency"], gross=gross, layers=tuple(mod.LAYERS), lines=tuple(lines), year=year)
