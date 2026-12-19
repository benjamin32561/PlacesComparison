"""Gibraltar: income tax (the lower of the Gross Income Based and the Allowances Based System), employee social
insurance, and the employee's workplace-pension minimum. Numbers: ``data/law/gi.json``.

Pay of GBP 11,450 or less is not taxed. The Gross Income Based System (GIBS) charges banded rates on the gross
assessable income less the capped pension-contribution deduction; the table depends on whether the gross income is
above GBP 25,000. The Allowances Based System (ABS) charges banded rates on the income after the allowances (the
personal allowance, the employee social-insurance allowance and, for low pay, the low-income allowance, all topped up
to the minimum allowance), less the general tax credit (GBP 300 or 2% of the tax, whichever is more, never more than the
tax). The tax is the lower of the two. Social insurance is 10% of pay, between a weekly minimum and a yearly maximum.
The workplace pension is 2% of pay from an annual pay of GBP 10,000.

Not encoded, for people outside the project's single earner: the allowances and credits that need a family or a
property (child, spouse, single-parent, home purchase, mortgage interest, nursery, dependent relative); the medical
insurance and life-assurance deductions; the allowance and credit of people aged 60 and over, and the social
insurance they do not pay; the regimes of Category 2, High Executive Possessing Specialist Skills and
non-residents; the ABS pension-contribution deduction (the module deducts the contribution under GIBS only, which can
only overstate the ABS tax and never changes a GIBS result); the first-twelve-months and employer-size phase-in of the
pension (the module charges it from the day the pay reaches GBP 10,000); the cut-off of employees who may opt out of
the pension. The health-scheme contribution is part of the social insurance and its share is not printed, so
``health`` is not a layer.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B")


def pension(gross: float, year: dict[str, Any]) -> float:
    """The employee's workplace-pension contribution under the Private Sector Pensions Act 2019.

    Parameters
    ----------
    gross:
        Yearly gross pay in GBP.
    year:
        The year's table.

    Returns
    -------
    float
        The employee rate on the whole pay from the lowest annual pay that qualifies; zero below it.

    Raises
    ------
    KeyError
        The table lacks a ``pension`` field.
    """
    p = year["pension"]
    return gross * p["employee_rate"] if gross >= p["pay_from"] else 0.0


def gibs_tax(gross: float, contribution: float, year: dict[str, Any]) -> float:
    """The tax under the Gross Income Based System.

    Parameters
    ----------
    gross:
        Yearly gross pay in GBP.
    contribution:
        The employee's pension contribution (deductible up to a cap).
    year:
        The year's table.

    Returns
    -------
    float
        Banded tax on the pay less the capped deduction; the band table is chosen by the gross pay (not above or above
        GBP 25,000).

    Raises
    ------
    KeyError
        The table lacks a ``gibs`` field.
    """
    g = year["gibs"]
    table = g["low_bands"] if gross <= g["threshold"] else g["high_bands"]
    return bands(max(0.0, gross - min(contribution, g["pension_deduction_max"])), table)


def abs_tax(gross: float, year: dict[str, Any]) -> float:
    """The tax under the Allowances Based System.

    Parameters
    ----------
    gross:
        Yearly gross pay in GBP.
    year:
        The year's table.

    Returns
    -------
    float
        Banded tax on the pay less the allowances (topped up to the minimum allowance), less the general tax credit,
        never below zero.

    Raises
    ------
    KeyError
        The table lacks an ``abs`` field.
    """
    a = year["abs"]
    low = next((amount for upper, amount in a["low_income_allowance"] if gross <= upper), 0) if gross > year["no_tax_up_to"] else 0
    allowances = max(a["minimum_allowance"], a["personal_allowance"] + a["social_insurance_allowance"] + low)
    tax = bands(max(0.0, gross - allowances), a["bands"])
    return max(0.0, tax - min(tax, max(a["credit_amount"], a["credit_rate"] * tax)))


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Gibraltar employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in GBP.
    year:
        The year's table from ``data/law/gi.json``.
    place:
        The place's parameters (none: Gibraltar is a single jurisdiction).

    Returns
    -------
    list[Line]
        Income tax (the lower of the two systems) and employee social insurance (A); the workplace-pension minimum (B).

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    src = year["sources"]
    si = year["social_insurance"]
    contribution = pension(gross, year)
    if gross <= year["no_tax_up_to"]:
        tax, system = 0.0, "no tax at this income"
    else:
        by_gibs, by_abs = gibs_tax(gross, contribution, year), abs_tax(gross, year)
        tax, system = (by_gibs, "Gross Income Based System") if by_gibs <= by_abs else (by_abs, "Allowances Based System")
    insurance = min(gross, max(si["weekly_minimum"] * si["weeks"], min(si["annual_maximum"], gross * si["rate"])))
    return [
        Line("A", f"Income tax ({system})", tax, src["income_tax"]),
        Line("A", "Employee social insurance (10%, between the weekly minimum and the yearly maximum)", insurance,
             src["social_insurance"]),
        Line("B", "Workplace pension, employee 2% (Private Sector Pensions Act 2019)", contribution, src["pension"]),
    ]
