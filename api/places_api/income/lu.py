"""Luxembourg: income tax (tax class 1) with the employment-fund contribution and the employee tax credits, the employee's
pension and dependency-insurance contributions, and the health-insurance contribution. Numbers: ``data/law/lu.json``.

The pay is read as 12 equal monthly pays. Pension and health contributions run on each month's pay up to the contribution
ceiling; the dependency contribution has no ceiling and is charged on pay above an abatement of a quarter of the social
minimum wage. The index adjustment of 1 June moves the ceiling and the abatement, so the year is two periods (five months
at the January values, seven at the June values). The taxable income is the gross pay less the employee expense allowance
(never more than the pay), the special-expense allowance and the pension and health contributions, rounded down to a
multiple of EUR 50; the tariff's tax is rounded down to the euro and a tax under EUR 12 is nil. The employment-fund
contribution is 7% of the tax on the income up to its threshold and 9% of the tax on the part above (rounded down to the
euro as in the tax administration's calculation, an assumption: the statute does not state the rounding of the
contribution). The refundable employee credits CIS and CI-CO2 come off the tax and may make it negative (a refund), which
the pension contribution always outweighs in ``A``. ``health`` is the 3.05% health contribution, never part of ``A``; B is
zero (the pension goes to the state pool).

Not modelled: the minimum contribution base (the social minimum wage for a full-time job, prorated to hours), the
dependency abatement's proration under 150 hours a month, a commuting deduction (home and job in one commune), a pay that
changes during the year, children, other tax classes, communal taxes (there are none on wages).
"""

from __future__ import annotations

import math
from typing import Any

from .core import Line, bands

LAYERS = ("A", "B", "health")


def credits(gross: float, year: dict[str, Any]) -> tuple[float, float]:
    """The employee tax credit (CIS) and the employee CO2 credit (CI-CO2) for a yearly gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    tuple[float, float]
        CIS and CI-CO2, each rounded up to the cent; zero below the minimum pay and from EUR 80,000.

    Raises
    ------
    KeyError
        The table lacks a credit field.
    """
    cis, co2 = year["credit_cis"], year["credit_co2"]
    if gross < cis["minimum"] or gross >= 80000:
        return 0.0, 0.0
    if gross <= cis["ramp_end"]:
        a = cis["ramp_start_amount"] + (gross - cis["minimum"]) * cis["ramp_rate"]
    elif gross <= cis["flat_end"]:
        a = cis["flat_amount"]
    else:
        a = cis["flat_amount"] - (gross - cis["flat_end"]) * cis["fall_rate"]
    b = co2["flat_amount"] if gross <= co2["flat_end"] else co2["flat_amount"] - (gross - co2["flat_end"]) * co2["fall_rate"]
    return math.ceil(a * 100 - 1e-9) / 100, math.ceil(b * 100 - 1e-9) / 100


def tariff_tax(taxable: float, year: dict[str, Any]) -> float:
    """The tax of the class 1 tariff on an adjusted taxable income, before the employment-fund contribution.

    Parameters
    ----------
    taxable:
        The taxable income in EUR (rounded down to a multiple of EUR 50 inside).
    year:
        The year's table.

    Returns
    -------
    float
        The unrounded tax on the rounded income.

    Raises
    ------
    KeyError
        The table lacks the tariff.
    """
    step = year["rounding_step"]
    return bands(math.floor(taxable / step) * step, year["tariff_class_1"])


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Luxembourg employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR, paid in 12 equal months.
    year:
        The year's table from ``data/law/lu.json``.
    place:
        The place's parameters (none: communes levy no wage tax).

    Returns
    -------
    list[Line]
        Income tax, employment-fund contribution, the credits (negative), pension and dependency contributions (A);
        health insurance (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    soc = year["social"]
    monthly = gross / 12
    capped = sum(p["months"] * min(monthly, p["ceiling"]) for p in year["periods"])
    dependency_base = sum(p["months"] * max(0.0, monthly - p["dependency_abatement"]) for p in year["periods"])
    pension = soc["pension_rate"] * capped
    health = soc["health_rate"] * capped
    dependency = soc["dependency_rate"] * dependency_base

    allowance = min(gross, year["employee_expense_allowance"])
    taxable = max(0.0, gross - allowance - year["special_expense_allowance"] - pension - health)
    tax = math.floor(tariff_tax(taxable, year))
    if tax < year["minimum_tax"]:
        tax = 0
    fund = year["employment_fund"]
    low_part = min(math.floor(taxable / year["rounding_step"]) * year["rounding_step"], fund["threshold_class_1"])
    low_tax = min(float(tax), bands(low_part, year["tariff_class_1"]))
    contribution = math.floor(fund["rate"] * low_tax + fund["high_rate"] * (tax - low_tax))
    cis, co2 = credits(gross, year)
    return [
        Line("A", "Income tax (class 1 tariff)", float(tax), src["tariff"]),
        Line("A", "Employment-fund contribution", float(contribution), src["employment_fund"]),
        Line("A", "Employee tax credits (CIS and CI-CO2, refundable)", -(cis + co2), src["credits"]),
        Line("A", "Pension insurance, employee share", pension, src["contribution_rates"]),
        Line("A", "Dependency insurance, employee share", dependency, src["contribution_rates"]),
        Line("health", "Health insurance, employee share (care 2.80% plus cash benefits 0.25%)", health,
             src["contribution_rates"]),
    ]
