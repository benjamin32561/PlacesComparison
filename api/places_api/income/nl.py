"""Netherlands: box 1 income tax and national-insurance premium, less the general tax credit and the labour credit.
Numbers: ``data/law/nl.json``.

Box 1 charges the first bracket at a combined rate (income tax plus the premium for the national insurances, both borne
by the employee), then two higher income-tax brackets. The general credit starts to fall above its phase-out income and
is zero from the top of the second bracket; the labour credit rises, flattens, then falls to zero. Credits only reduce
the tax, never below zero. Dutch income tax has no regional or municipal part. A pension scheme is compulsory only in
sectors with a declared-mandatory industry fund, so the employee's minimum (B) is zero. The Zvw income-related health
contribution is the employer's, and the employee's basic premium is a flat insurer premium, so ``health`` is not a layer.

Not encoded (the law has them, the single earner does not use them): the 30% ruling, the higher credits and lower tax
from the state-pension age, the credits for children and fiscal partners, the elderly and young-disabled credits, the
mortgage-interest and other deductions, box 2 and box 3, and the health-care allowance (zorgtoeslag, a benefit). At low
pay the credits exceed the tax and premium and A is zero; the law does not pay the excess to a single earner.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B")


def general_credit(income: float, table: dict[str, Any]) -> float:
    """The general tax credit (algemene heffingskorting).

    Parameters
    ----------
    income:
        Yearly taxable income (verzamelinkomen) in EUR.
    table:
        The year's ``general_credit`` table.

    Returns
    -------
    float
        The full credit up to the phase-out income, falling linearly to zero at ``zero_from``.

    Raises
    ------
    KeyError
        The table lacks a field the credit needs.
    """
    if income > float(table["zero_from"]):
        return 0.0
    excess = max(0.0, income - float(table["phase_out_from"]))
    return max(0.0, float(table["max"]) - float(table["phase_out_rate"]) * excess)


def labour_credit(income: float, table: dict[str, Any]) -> float:
    """The labour credit (arbeidskorting).

    Parameters
    ----------
    income:
        Yearly labour income (arbeidsinkomen) in EUR.
    table:
        The year's ``labour_credit`` table: rows ``upto`` / ``base`` / ``rate`` / ``from``, the credit in a row being
        ``base + rate × (income − from)``.

    Returns
    -------
    float
        The credit; zero above the last row.

    Raises
    ------
    KeyError
        The table lacks a field the credit needs.
    """
    for row in table["bands"]:
        if income <= float(row["upto"]):
            return max(0.0, float(row["base"]) + float(row["rate"]) * (income - float(row["from"])))
    return 0.0


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Dutch employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR (also taken as taxable income and labour income).
    year:
        The year's table from ``data/law/nl.json``.
    place:
        The place's parameters (none: the law is national).

    Returns
    -------
    list[Line]
        Box 1 tax and premium net of the credits (A); an empty B (no statutory employee pension).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    tax = bands(gross, year["box1_bands"])
    credits = general_credit(gross, year["general_credit"]) + labour_credit(gross, year["labour_credit"])
    return [
        Line("A", "Box 1 income tax and national-insurance premium, net of general and labour credits",
             max(0.0, tax - credits), src["box1"]),
    ]
