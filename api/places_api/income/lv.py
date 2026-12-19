"""Latvia: income tax, the employee's state social insurance contribution (with its health share shown separately), and
the solidarity tax on pay above the contribution ceiling. Numbers: ``data/law/lv.json``.

The employee's social insurance rate applies to pay up to the ceiling; one percentage point of the total rate (the
employee's half of it) is earmarked for health care and is the ``health`` layer, so ``A`` carries the rest. Above the
ceiling the same contribution rate keeps being withheld as solidarity tax and the year-end refund of the difference goes
only to the employer, so the employee keeps paying the employee rate on that pay. Income tax is charged on the year's
taxable income: the social contributions, the solidarity tax and the untaxed minimum are deducted from pay up to the
ceiling (and from pay above it only if the pay below is not enough), then the lower rate applies up to the ceiling and
the higher rate above it, plus a surcharge on taxable income above a threshold. The employer's contribution is excluded.
Riga levies no municipal income tax. The funded-pension (II-pillar) 6% is a share of the contributions already paid, so
the employee pays nothing extra and ``B`` has no lines.

Across all pay levels: since 2025 the untaxed minimum is one fixed amount for everyone (the earlier minimum that fell
with income is abolished), applied whatever the pay, and it can never push taxable income below zero, so low pay owes only
the social contribution. Not modelled, because they do not apply to the single 27-year-old employee: the pensioner's
untaxed minimum, the allowance for dependants, and the justified-expense deductions (education, medical, donations,
pension-fund payments), which are claimed on the year-end return. Not attributed to the employee: the health point inside
the solidarity tax on pay above the ceiling (the law splits that tax 1 / 14 / 10 points by purpose, not by payer), so
``health`` stops at the ceiling and the whole employee solidarity tax is in ``A``. The surcharge base is the year's taxable
income over its threshold, as the law and VID describe it.
"""

from __future__ import annotations

from typing import Any

from .core import Line

LAYERS = ("A", "B", "health")

MONTHS = 12


def income_tax(gross: float, deductions: float, year: dict[str, Any]) -> float:
    """Income tax on the year's taxable income, with the surcharge.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    deductions:
        Social contributions, solidarity tax and untaxed minimum for the year, deducted before the tax.
    year:
        The year's table.

    Returns
    -------
    float
        The lower rate on pay up to the ceiling after the deductions, the higher rate on pay above it (reduced only by
        any deductions the pay below the ceiling could not cover), and the surcharge on taxable income above its
        threshold.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    ceiling = year["social_ceiling"]
    low = max(0.0, min(gross, ceiling) - deductions)
    high = max(0.0, gross - ceiling - max(0.0, deductions - min(gross, ceiling)))
    surcharge = year["surcharge"]
    return (low * year["income_tax_rates"][0] + high * year["income_tax_rates"][1]
            + max(0.0, low + high - surcharge["threshold"]) * surcharge["rate"])


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Latvian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR, taken as twelve equal salaries.
    year:
        The year's table from ``data/law/lv.json``.
    place:
        The place's parameters; Latvia has no municipal income tax, so none are used.

    Returns
    -------
    list[Line]
        Income tax, the social insurance contribution without its health share, and the solidarity tax (A); the health
        share of the social insurance contribution (health). B has no lines.

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    ceiling = year["social_ceiling"]
    below, above = min(gross, ceiling), max(0.0, gross - ceiling)
    health = below * year["health_rate"]
    social = below * (year["social_rate"] - year["health_rate"])
    solidarity = above * year["social_rate"]
    deductions = below * year["social_rate"] + solidarity + year["untaxed_minimum_monthly"] * MONTHS
    return [
        Line("A", "Income tax", income_tax(gross, deductions, year), src["income_tax"]),
        Line("A", "State social insurance, employee (without the health share)", social, src["social_insurance"]),
        Line("A", "Solidarity tax, employee share on pay above the ceiling", solidarity, src["solidarity_tax"]),
        Line("health", "Health share of the state social insurance contribution", health, src["health_share"]),
    ]
