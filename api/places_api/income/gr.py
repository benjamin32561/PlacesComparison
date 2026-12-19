"""Greece: income tax and the employee's EFKA contributions, with the health share and the TEKA pension account split
out. Numbers: ``data/law/gr.json``.

Contributions are charged on the insurable pay: the gross pay up to 14 times the monthly ceiling (the person is paid in
14 statutory payments, each capped by its own ceiling, so the annual cap is 14 ceilings). The employee pays main
pension, sickness care in kind, sickness cash benefit and unemployment/other (EFKA), and 3% to TEKA (an individual
supplementary-pension account, B) when the person's first insured work in Greece began after 2021 (otherwise that 3%
goes to e-EFKA's pay-as-you-go branch and counts in A). The health share is the care-in-kind plus cash-sickness rates;
it is its own layer and is never part of A. The taxable income is the pay less every employee contribution. The scale
is the one for taxpayers aged 26 to 30 with no children; the tax reduction of art. 16 KFE comes off the tax, never
below zero.

Not encoded, for people outside the project's single earner: the scales for taxpayers up to 25 or over 30 and for
taxpayers with children, and their higher tax reductions (the person is 27 with no children); the minimum insurable
pay below which EFKA still charges (the person's pay is at least the minimum wage); the lower contribution classes
of other insurance codes (KPK); the special employment-income reliefs for the Greek islands and border areas.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B", "health")


def tax_reduction(taxable: float, year: dict[str, Any]) -> float:
    """The tax reduction of art. 16 of the Greek Income Tax Code for an employee with no children.

    Parameters
    ----------
    taxable:
        The taxable income, in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The full reduction up to the limit; above it, less the stated amount per EUR 1,000 of the excess, never below
        zero.

    Raises
    ------
    KeyError
        The table lacks a ``tax_reduction`` field.
    """
    r = year["tax_reduction"]
    return max(0.0, r["amount"] - r["per_thousand"] * max(0.0, taxable - r["from"]) / 1000)


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Greek employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/gr.json``.
    place:
        The place's parameters (none: Greece has no municipal income tax).

    Returns
    -------
    list[Line]
        Income tax and the EFKA main-pension and unemployment contributions (A); the TEKA account contribution (B); the
        health share of the EFKA contributions (health).

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    src = year["sources"]
    efka = year["efka"]
    insurable = min(gross, year["payments"] * year["ceiling_monthly"])
    pension = insurable * efka["main_pension"]
    unemployment = insurable * efka["unemployment"]
    care = insurable * efka["health_in_kind"]
    cash = insurable * efka["health_cash"]
    teka = insurable * year["teka"]["rate"]
    taxable = max(0.0, gross - pension - unemployment - care - cash - teka)
    tax = bands(taxable, year["income_tax_bands"])
    tax = max(0.0, tax - tax_reduction(taxable, year))
    lines = [
        Line("A", "Income tax (scale for taxpayers aged 26-30, no children)", tax, src["income_tax"]),
        Line("A", "EFKA main pension contribution (employee 6.67%)", pension, src["efka_rates"]),
        Line("A", "EFKA unemployment and other contributions (employee 1.65%)", unemployment, src["efka_rates"]),
        Line("health", "EFKA sickness care in kind (employee 1.65%)", care, src["efka_rates"]),
        Line("health", "EFKA sickness cash benefit (employee 0.40%)", cash, src["efka_rates"]),
    ]
    if year["teka"]["applies"]:
        lines.append(Line("B", "TEKA supplementary pension account (employee 3%)", teka, src["teka"]))
    else:
        lines.append(Line("A", "e-EFKA supplementary pension (employee 3%)", teka, src["efka_rates"]))
    return lines
