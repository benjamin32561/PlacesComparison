"""Lithuania: personal income tax (GPM) with the non-taxable amount (NPD), the employee's state social insurance (VSD),
and the employee's compulsory health insurance (PSD, the health layer). Numbers: ``data/law/lt.json``.

The bands of the income tax are set in multiples of the year's average wage (VDU): 20% up to the first multiple, 25% up to
the second, 32% above. The yearly NPD is subtracted from pay first: it is the full amount up to twelve minimum monthly
wages of pay and then falls by a fixed share of each euro above that, to nothing. VSD is a rate on pay up to a ceiling of 60
average wages; PSD is a rate on all pay with no ceiling and no floor for an employee. The contributions are not deductible
from the income tax. The employer's contributions are excluded. There is no municipal income tax. Employees are no longer
auto-enrolled into second-pillar pension saving from 2026 (joining is voluntary and costs a further 3% of pay), so ``B``
has no lines.

Across all pay levels: below the NPD the income tax is zero and the two contributions are still paid in full; the VSD
stops growing at the ceiling while the PSD and the top income-tax rate keep rising with pay. Not modelled, because they do
not apply to the single 27-year-old employee: the larger fixed NPD for people with reduced capacity for work, the
additional NPD for children (from 2027, for parents), and the voluntary 3% pension contribution with its State incentive.
The annual NPD is used, as the year-end return settles it, rather than a month-by-month NPD.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands, between

LAYERS = ("A", "B", "health")

MONTHS = 12


def npd(gross: float, year: dict[str, Any]) -> float:
    """The yearly non-taxable amount (NPD) for employment pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The full amount (twelve times the monthly maximum) up to twelve minimum monthly wages of pay; above that the full
        amount minus the slope times the pay above that limit, never below zero.

    Raises
    ------
    KeyError
        The table lacks ``npd``.
    """
    law = year["npd"]
    limit = law["minimum_wage_monthly"] * MONTHS
    return max(0.0, law["monthly_max"] * MONTHS - law["slope"] * max(0.0, gross - limit))


def income_tax(gross: float, year: dict[str, Any]) -> float:
    """Personal income tax on employment pay after the NPD.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        Tax on pay minus the NPD (never below zero), with the band limits at their multiples of the average wage.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    vdu = year["average_wage"]
    table = [[None if multiple is None else multiple * vdu, rate] for multiple, rate in year["income_tax_bands"]]
    return bands(max(0.0, gross - npd(gross, year)), table)


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Lithuanian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/lt.json``.
    place:
        The place's parameters; Lithuania has no municipal income tax, so none are used.

    Returns
    -------
    list[Line]
        Income tax and VSD (A), PSD (health). B has no lines.

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    ceiling = year["social_ceiling_multiple"] * year["average_wage"]
    return [
        Line("A", "Personal income tax (GPM)", income_tax(gross, year), src["income_tax"]),
        Line("A", "State social insurance (VSD), employee", between(gross, year["vsd_rate"], 0.0, ceiling),
             src["social_insurance"]),
        Line("health", "Compulsory health insurance (PSD), employee", gross * year["psd_rate"], src["health_insurance"]),
    ]
