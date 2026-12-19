"""Czechia: personal income tax on employment income, employee social insurance, and the employee's share of public health
insurance. Numbers: ``data/law/cz.json``.

Income tax is charged on the gross pay rounded down to CZK 100 (the super-gross wage is abolished and employee insurance is
not deductible): 15% up to 36 times the average wage and 23% above, less the basic taxpayer credit, rounded up to whole
crowns. Social insurance (pension and sickness) is a percentage of each month's pay up to a yearly cap of 48 times the
average wage, applied as a running total; each month's premium is rounded up to whole crowns. Health insurance is 13.5% of
each month's pay, rounded up, of which the employee pays one third (rounded up), with no cap; it is its own layer. The law
forces no employee contribution to a personal pension account, so ``B`` has no lines. There is no local income tax.
"""

from __future__ import annotations

import math
from typing import Any

from .core import Line, bands

LAYERS = ("A", "B", "health")

MONTHS = 12


def up(amount: float) -> int:
    """Round up to whole crowns, ignoring floating-point noise.

    Parameters
    ----------
    amount:
        An amount in CZK.

    Returns
    -------
    int
        The smallest whole number not below the amount (to six decimals).

    Raises
    ------
    This function does not raise.
    """
    return math.ceil(round(amount, 6))


def income_tax(gross: float, year: dict[str, Any]) -> int:
    """Income tax for the year after the basic credit.

    Parameters
    ----------
    gross:
        Yearly gross pay in CZK.
    year:
        The year's table.

    Returns
    -------
    int
        Tax on the gross rounded down to the base rounding, less the basic credit, rounded up to whole crowns, never below
        zero.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    t = year["income_tax"]
    step = t["base_rounding"]
    base = math.floor(gross / step) * step
    table = [[None if hi is None else hi * year["average_wage"], rate] for hi, rate in t["bands_in_average_wages"]]
    return max(0, up(bands(base, table) - t["basic_credit"]))


def social(gross: float, year: dict[str, Any]) -> int:
    """Employee social insurance for the year.

    Parameters
    ----------
    gross:
        Yearly gross pay in CZK, paid evenly over twelve months.
    year:
        The year's table.

    Returns
    -------
    int
        The sum of twelve monthly premiums, each the employee rate on that month's pay (rounded up to whole crowns) up to
        what is left of the yearly cap, rounded up to whole crowns.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    s = year["social"]
    left = float(s["max_base_in_average_wages"] * year["average_wage"])
    month = up(gross / MONTHS)
    total = 0
    for _ in range(MONTHS):
        base = min(month, left)
        left -= base
        total += up(base * s["employee_rate"])
    return total


def health(gross: float, year: dict[str, Any]) -> int:
    """The employee's share of health insurance for the year.

    Parameters
    ----------
    gross:
        Yearly gross pay in CZK, paid evenly over twelve months.
    year:
        The year's table.

    Returns
    -------
    int
        Twelve times the employee's third of each month's premium; the premium is the rate on the month's pay rounded up,
        and the third is rounded up, to whole crowns. There is no cap.

    Raises
    ------
    KeyError
        The table lacks ``health``.
    """
    h = year["health"]
    premium = up(up(gross / MONTHS) * h["total_rate"])
    return MONTHS * up(premium / h["employee_share"])


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Czech employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in CZK.
    year:
        The year's table from ``data/law/cz.json``.
    place:
        The place's parameters (none: the law is national and there is no municipal income tax).

    Returns
    -------
    list[Line]
        Income tax and employee social insurance (A), no B line (no mandatory personal pension account), the employee's
        health insurance (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    return [
        Line("A", "Income tax (daň z příjmů)", float(income_tax(gross, year)), src["income_tax"]),
        Line("A", "Social insurance, employee (pension 6.5% + sickness 0.6%)", float(social(gross, year)),
             src["social"]),
        Line("health", "Public health insurance, employee third of 13.5%", float(health(gross, year)), src["health"]),
    ]
