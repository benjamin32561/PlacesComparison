"""Israel: income tax, the employee's Bituach Leumi (national insurance), the health-insurance tax, and the mandatory
pension's employee minimum. Numbers: ``data/law/il.json``.

Income tax is charged on the whole gross pay (an employee has no deductions) under the progressive bands, plus the 3%
surtax (mas yesef) on pay above its threshold; credit points and the section 45A pension credit are then taken off the
tax, never below zero. Bituach Leumi and the health tax are each a reduced rate up to a monthly ceiling and a full rate
from there to the maximum insured pay; both are applied to the year as twelve months. The mandatory pension (extension
order) obliges the employee to pay 6% of pay up to the national average wage. There is no local income tax. Bituach Leumi
goes to ``A`` with the income tax and the health tax is its own layer.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands, between

LAYERS = ("A", "B", "health")

MONTHS = 12


def income_tax(gross: float, year: dict[str, Any]) -> float:
    """Income tax after credit points and the pension credit.

    Parameters
    ----------
    gross:
        Yearly gross pay in ILS.
    year:
        The year's table.

    Returns
    -------
    float
        Tax on the bands plus the surtax, minus the credit points and the section 45A credit, never below zero.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    surtax = year["surtax"]
    tax = bands(gross, year["bands"]) + between(gross, surtax["rate"], surtax["threshold"])
    points = year["credit_points"] * year["credit_point_value_monthly"] * MONTHS
    credit = year["pension_credit"]
    base = min(
        pension(gross, year),
        credit["max_share_of_pay"] * min(gross, credit["qualifying_pay_monthly"] * MONTHS),
    )
    return max(0.0, tax - points - credit["rate"] * base)


def pension(gross: float, year: dict[str, Any]) -> float:
    """The employee's mandatory pension contribution.

    Parameters
    ----------
    gross:
        Yearly gross pay in ILS.
    year:
        The year's table.

    Returns
    -------
    float
        The employee rate on pay up to the national average wage.

    Raises
    ------
    KeyError
        The table lacks ``pension``.
    """
    p = year["pension"]
    return p["employee_rate"] * min(gross, p["average_wage_monthly"] * MONTHS)


def two_rate(gross: float, table: dict[str, Any]) -> float:
    """A contribution with a reduced rate up to a ceiling and a full rate above it, up to the maximum pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in ILS.
    table:
        ``reduced_ceiling_monthly``, ``max_monthly``, ``reduced_rate`` and ``full_rate``.

    Returns
    -------
    float
        The yearly amount.

    Raises
    ------
    KeyError
        The table lacks a field.
    """
    low = table["reduced_ceiling_monthly"] * MONTHS
    return (between(gross, table["reduced_rate"], 0.0, low)
            + between(gross, table["full_rate"], low, table["max_monthly"] * MONTHS))


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from an Israeli employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in ILS.
    year:
        The year's table from ``data/law/il.json``.
    place:
        The place's parameters (none: the law is national).

    Returns
    -------
    list[Line]
        Income tax and Bituach Leumi (A), the mandatory pension minimum (B), the health tax (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    return [
        Line("A", "Income tax", income_tax(gross, year), src["income_tax"]),
        Line("A", "Bituach Leumi (national insurance), employee", two_rate(gross, year["national_insurance"]),
             src["national_insurance"]),
        Line("B", "Mandatory pension, employee minimum", pension(gross, year), src["pension"]),
        Line("health", "Health insurance tax (mas briut)", two_rate(gross, year["health"]), src["health"]),
    ]
