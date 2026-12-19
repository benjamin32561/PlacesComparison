"""Romania: income tax (with the personal deduction), the employee's CAS pension contribution (with its Pillar II part), and
the CASS health contribution. Numbers: ``data/law/ro.json``.

CAS is 25% of the whole wage with no cap; by law 4.75% of the wage goes into the employee's own Pillar II private pension
account, which is ``B``, and the rest to the state pension, which is ``A``. CASS is 10% of the whole wage with no cap and is
its own layer. Income tax is 10% of the monthly wage less CAS, CASS and the personal deduction (Codul fiscal art. 77): for
a taxpayer with no dependants and over 26, 20% of the minimum wage when the monthly gross is at most the minimum wage,
falling by half a point for every started RON 50 above it, to nothing above the minimum wage plus RON 2,000. The deduction
is worked month by month; the minimum wage changed in July 2026, so the year is two halves. There is no local income tax.
"""

from __future__ import annotations

import math
from typing import Any

from .core import Line

LAYERS = ("A", "B", "health")

MONTHS = 12


def deduction(monthly: float, minimum: float, rule: dict[str, Any]) -> float:
    """The basic personal deduction for one month, for a taxpayer with no dependants.

    Parameters
    ----------
    monthly:
        The monthly gross pay in RON.
    minimum:
        The gross minimum wage in force that month.
    rule:
        ``personal_deduction`` from the year's table: ``threshold_above_minimum``, ``base_rate``, ``step`` and
        ``step_rate``.

    Returns
    -------
    float
        ``base_rate`` of the minimum wage up to the minimum wage, then that rate less ``step_rate`` for each started
        ``step`` of pay above it; zero above the minimum wage plus ``threshold_above_minimum``.

    Raises
    ------
    KeyError
        The rule lacks a field.
    """
    if monthly > minimum + rule["threshold_above_minimum"]:
        return 0.0
    steps = max(0, math.ceil(round((monthly - minimum) / rule["step"], 9)))
    return max(0.0, rule["base_rate"] - steps * rule["step_rate"]) * minimum


def income_tax(gross: float, year: dict[str, Any]) -> float:
    """Income tax for the year, month by month.

    Parameters
    ----------
    gross:
        Yearly gross pay in RON, paid evenly over twelve months.
    year:
        The year's table.

    Returns
    -------
    float
        The rate on each month's pay less CAS, CASS and the personal deduction (never below zero), summed over the
        minimum-wage periods of the year.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    monthly = gross / MONTHS
    contributions = monthly * (year["cas"]["rate"] + year["cass"]["rate"])
    tax = 0.0
    for period in year["minimum_wage"]:
        ded = deduction(monthly, period["monthly"], year["personal_deduction"])
        tax += period["months"] * max(0.0, monthly - contributions - ded) * year["income_tax"]["rate"]
    return tax


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Romanian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in RON.
    year:
        The year's table from ``data/law/ro.json``.
    place:
        The place's parameters (none: the law is national and there is no municipal income tax).

    Returns
    -------
    list[Line]
        Income tax and the state-pension part of CAS (A), the Pillar II part of CAS (B), CASS (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    cas, pillar, cass = year["cas"], year["cas"]["pillar_two_rate"], year["cass"]["rate"]
    return [
        Line("A", "Income tax (impozit pe venit)", income_tax(gross, year), src["income_tax"]),
        Line("A", "CAS, state pension part", gross * (cas["rate"] - pillar), src["cas"]),
        Line("B", "CAS Pillar II private pension part", gross * pillar, src["pillar_two"]),
        Line("health", "CASS (health insurance contribution)", gross * cass, src["cass"]),
    ]
