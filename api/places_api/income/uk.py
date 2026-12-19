"""United Kingdom: income tax (rest-of-UK or Scottish bands), Class 1 employee National Insurance, and the employee's
automatic-enrolment pension minimum. Numbers: ``data/law/uk.json``.

The personal allowance falls by £1 for every £2 of income above the taper point, to zero. Income-tax bands apply to
income after the allowance (taxable income). National Insurance (category A) is charged between the primary threshold
and the upper earnings limit at the main rate, and above it at the upper rate. The automatic-enrolment minimum is the
employee rate on qualifying earnings (pay between the lower and upper limits). There is no income-based health payment
(the NHS is free at the point of use), so ``health`` is not a layer here.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands, between

LAYERS = ("A", "B")


def allowance(gross: float, year: dict[str, Any]) -> float:
    """The personal allowance after its taper.

    Parameters
    ----------
    gross:
        Yearly income in GBP.
    year:
        The year's table.

    Returns
    -------
    float
        The allowance: the full allowance below the taper point, then £1 less per £2 above it, never below zero.

    Raises
    ------
    KeyError
        The table lacks ``personal_allowance`` or ``allowance_taper_from``.
    """
    full = float(year["personal_allowance"])
    excess = max(0.0, gross - float(year["allowance_taper_from"]))
    return max(0.0, full - excess / 2)


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a UK employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in GBP.
    year:
        The year's table from ``data/law/uk.json``.
    place:
        The place's parameters: ``income_tax`` is ``scotland`` for a Scottish taxpayer, else rest-of-UK bands.

    Returns
    -------
    list[Line]
        Income tax and National Insurance (A), the automatic-enrolment minimum (B).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    scottish = place.get("income_tax") == "scotland"
    taxable = max(0.0, gross - allowance(gross, year))
    src = year["sources"]
    ni = year["national_insurance"]
    ae = year["auto_enrolment"]
    return [
        Line("A", "Income tax (Scotland)" if scottish else "Income tax (England, Wales, Northern Ireland)",
             bands(taxable, year["bands"]["scotland" if scottish else "rest_of_uk"]), src["income_tax"]),
        Line("A", "Class 1 employee National Insurance",
             between(gross, ni["main_rate"], ni["primary_threshold"], ni["upper_earnings_limit"])
             + between(gross, ni["upper_rate"], ni["upper_earnings_limit"]), src["national_insurance"]),
        Line("B", "Automatic-enrolment pension, employee minimum",
             between(gross, ae["employee_rate"], ae["lower"], ae["upper"]), src["auto_enrolment"]),
    ]
