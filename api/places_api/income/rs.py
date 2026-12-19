"""Serbia: salary tax, the employee's social contributions and the annual personal income tax. Numbers:
``data/law/rs.json``.

Salary tax is 10% of the monthly gross minus the monthly non-taxable amount (ZPDG art. 15a, 16). The employee's pension,
health and unemployment contributions are charged on the monthly gross held between the minimum and the maximum base
(Zakon o doprinosima art. 37, 42, 44). Anyone whose income after those is above 3 average annual wages also owes the
annual income tax (art. 87-89): income after salary tax and contributions, less 3 average annual wages for a person under
40 (not more than the income), less the 3-wage non-taxable amount, less the personal deduction (40% of the average annual
wage, at most half the income), taxed at 10% up to 6 average annual wages and 15% above. The average annual wage of the
year is only published the following February; the law file holds a provisional value until then. ``A`` is the salary
tax, the annual tax, the pension and the unemployment contribution; ``health`` is the health contribution (never part of
``A``); the law forces nothing into an individual account, so ``B`` has no lines.

A person paid less than the minimum monthly base (RSD 51,297) still pays the contributions on it, so at very low pay the
contributions can exceed the pay. Not encoded: part-time and several-employer rules (the non-taxable amount and the minimum
base are proportional to working time), reliefs for newly employed or newly settled persons, dependants in the annual
tax, and the other income that the annual tax adds up.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B", "health")

MONTHS = 12


def annual_tax(income: float, year: dict[str, Any]) -> float:
    """The annual personal income tax on a year's income after salary tax and contributions.

    Parameters
    ----------
    income:
        The salary income of the year after salary tax and the employee's contributions, in RSD.
    year:
        The year's table.

    Returns
    -------
    float
        The annual tax: zero when the income does not pass the threshold, else the banded tax on the income less the
        under-40 reduction, the non-taxable amount and the personal deduction.

    Raises
    ------
    KeyError
        The table lacks the ``annual_tax`` block.
    """
    law = year["annual_tax"]
    wage = float(law["average_annual_wage"])
    if law["age"] < law["under_age"]:
        income -= min(income, law["under_age_reduction_multiple"] * wage)
    taxable_income = max(0.0, income - law["threshold_multiple"] * wage)
    deduction = min(law["personal_deduction_share"] * wage, law["deduction_cap_share_of_income"] * taxable_income)
    table = [[None if m is None else m * wage, rate] for m, rate in law["bands_by_multiple"]]
    return bands(taxable_income - deduction, table)


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Serbian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in RSD (twelve equal monthly salaries).
    year:
        The year's table from ``data/law/rs.json``.
    place:
        The place's parameters (none: tax and contributions are national).

    Returns
    -------
    list[Line]
        Salary tax, annual income tax, pension and unemployment contributions (A), the health contribution (health).
        No B line.

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    c = year["contributions"]
    monthly = gross / MONTHS
    base = min(max(monthly, c["min_monthly_base"]), c["max_monthly_base"]) * MONTHS
    salary_tax = max(0.0, monthly - year["non_taxable_monthly"]) * year["salary_tax_rate"] * MONTHS
    pension = base * c["pension_rate"]
    health = base * c["health_rate"]
    unemployment = base * c["unemployment_rate"]
    income = gross - salary_tax - pension - health - unemployment
    return [
        Line("A", "Salary tax (10%)", salary_tax, src["salary_tax"]),
        Line("A", "Annual personal income tax", annual_tax(income, year), src["annual_tax"]),
        Line("A", "Pension and disability insurance contribution (employee)", pension, src["contributions"]),
        Line("A", "Unemployment insurance contribution (employee)", unemployment, src["contributions"]),
        Line("health", "Health insurance contribution (employee)", health, src["contributions"]),
    ]
