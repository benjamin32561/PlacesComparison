"""Bulgaria: the employee's social-security contributions, health insurance contribution, universal pension fund
contribution and the flat personal income tax. Numbers: ``data/law/bg.json``.

Every contribution is charged on the monthly insurable income held between the year's minimum and maximum (both rise
part-way through 2026, so the year is a number of months at each pair); the module treats the year as twelve equal months.
The minimum is the lowest of the legal tables (unskilled work in an ordinary activity); the higher minimums of managers,
specialists, technicians and some activities, and the proportional minimum of part-time contracts, are not encoded. A
person paid below the minimum still pays the contributions on the minimum, so at very low pay the contributions can exceed
the pay. The personal
income tax is a flat 10% on the pay after all of the employee's mandatory contributions (ZDDFL art. 42(2), art. 48(1));
an employee has no personal allowance and there is no municipal income tax. ``A`` is the income tax plus the pension,
sickness and maternity and unemployment contributions; ``health`` is the employee's share of the health insurance
contribution (never part of ``A``); ``B`` is the employee's share into the universal pension fund, the compulsory second
pension pillar for those born after 1959.
"""

from __future__ import annotations

from typing import Any

from .core import Line

LAYERS = ("A", "B", "health")

MONTHS = 12


def insured_base(gross: float, year: dict[str, Any]) -> float:
    """The yearly insurable income: twelve months of pay, each held between its month's minimum and maximum.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The sum over the year's periods of ``months × min(max(monthly pay, floor), cap)``.

    Raises
    ------
    KeyError
        The table lacks ``insurable_income_monthly``.
    """
    monthly = gross / MONTHS
    return sum(
        p["months"] * min(max(monthly, float(p["floor"])), float(p["cap"])) for p in year["insurable_income_monthly"]
    )


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Bulgarian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/bg.json``.
    place:
        The place's parameters (none: contributions and tax are national).

    Returns
    -------
    list[Line]
        Pension, sickness and maternity and unemployment contributions and the income tax (A), the universal pension
        fund contribution (B), the health insurance contribution (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    rates = year["employee_rates"]
    src = year["sources"]
    base = insured_base(gross, year)
    social = {k: base * float(rates[k]) for k in rates}
    taxable = max(0.0, gross - sum(social.values()))
    return [
        Line("A", "Income tax (flat 10%)", taxable * float(year["income_tax_rate"]), src["income_tax"]),
        Line("A", "Pension fund contribution (employee)", social["pension"], src["contributions"]),
        Line("A", "General sickness and maternity contribution (employee)", social["sickness_maternity"], src["contributions"]),
        Line("A", "Unemployment contribution (employee)", social["unemployment"], src["contributions"]),
        Line("B", "Universal pension fund contribution (employee)", social["universal_pension_fund"], src["upf"]),
        Line("health", "Health insurance contribution (employee 40% of 8%)", social["health"], src["health"]),
    ]
