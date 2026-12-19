"""Ireland: income tax with credits, the Universal Social Charge, employee PRSI (Class A), and the employee's
auto-enrolment (MyFutureFund) contribution. Numbers: ``data/law/ie.json``.

Income tax is charged on the whole gross pay at the standard rate up to the rate band and at the higher rate above it;
the personal, employee (PAYE) and rent tax credits are then taken off the tax, never below zero. The employee credit is
the full amount only from a set pay and 20% of pay below it; the rent credit is taken last and only against the tax
still due. The Universal Social Charge is charged on the whole gross pay under its bands, unless income is at or below
the exemption limit. Employee PRSI is a flat rate on all pay, and the rate steps up part-way through the year, so it is
applied to each stretch of the year's months; it is charged on weekly pay (the year's pay over 52 weeks): none at or below
the weekly floor, and between the floor and the upper end of the tapered band the weekly charge is cut by a credit that
falls by one sixth of the pay above the floor. There is no local income tax. MyFutureFund takes a share of gross pay up
to a maximum pay for an employee of eligible age and pay. The USC and PRSI go to ``A`` with the income tax; neither is a
health payment, so ``health`` is not a layer here.

Not modelled, because they do not apply to the single 27-year-old employee: the USC reduced rates (people over 70 and
medical-card holders), the higher USC rate on self-employed income, and the Earned Income Credit (a PAYE employee gets the
employee credit instead). Not modelled because the model is coarser than the law: PRSI is really charged per payroll week,
so a year with 53 contribution weeks and uneven weekly pay are ignored.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands, between

LAYERS = ("A", "B")

WEEKS = 52
MONTHS = 12


def income_tax(gross: float, year: dict[str, Any]) -> float:
    """Income tax after the personal, employee and rent tax credits.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        Tax on the rate band and balance, minus the personal credit and the employee credit (the full amount, or its
        share of pay when that is less), never below zero; then minus the rent credit, but only up to the tax still due.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    credits = year["credits"]
    employee = min(credits["employee"], credits["employee_share_of_pay"] * gross)
    tax = max(0.0, bands(gross, year["income_tax_bands"]) - credits["personal"] - employee)
    return tax - min(credits["rent"], tax)


def usc(gross: float, year: dict[str, Any]) -> float:
    """The Universal Social Charge on the whole pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        Zero when pay is at or below the exemption limit, otherwise the banded charge on all of it.

    Raises
    ------
    KeyError
        The table lacks ``usc_bands`` or ``usc_exemption``.
    """
    if gross <= year["usc_exemption"]:
        return 0.0
    return bands(gross, year["usc_bands"])


def prsi(gross: float, year: dict[str, Any]) -> float:
    """Employee PRSI under Class A, with the tapered credit.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR, taken as equal pay in every one of 52 weeks.
    year:
        The year's table.

    Returns
    -------
    float
        For each stretch of the year's months, that share of 52 weeks of (weekly pay × the stretch's rate − the weekly
        credit), never below zero per week; nothing when weekly pay is at or below the floor.

    Raises
    ------
    KeyError
        The table lacks ``prsi``.
    """
    law = year["prsi"]
    weekly = gross / WEEKS
    if weekly <= law["weekly_floor"]:
        return 0.0
    credit = law["credit"]
    relief = 0.0
    if weekly <= credit["weekly_limit"]:
        relief = min(credit["max"], credit["max"] - (weekly - credit["taper_from"]) / credit["taper_divisor"])
    return sum(WEEKS * months / MONTHS * max(0.0, weekly * rate - max(0.0, relief)) for months, rate in law["rates"])


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from an Irish PAYE employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/ie.json``.
    place:
        The place's parameters; Ireland has no local income tax, so none are used.

    Returns
    -------
    list[Line]
        Income tax, the Universal Social Charge and PRSI (A), the MyFutureFund employee contribution (B).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    ae = year["auto_enrolment"]
    enrolled = ae["min_age"] <= year["age"] <= ae["max_age"] and gross >= ae["min_pay"]
    return [
        Line("A", "Income tax (after credits)", income_tax(gross, year), src["income_tax"]),
        Line("A", "Universal Social Charge", usc(gross, year), src["usc"]),
        Line("A", "PRSI Class A, employee", prsi(gross, year), src["prsi"]),
        Line("B", "Auto-enrolment (MyFutureFund), employee contribution",
             between(gross, ae["employee_rate"], 0.0, ae["max_pay"]) if enrolled else 0.0, src["auto_enrolment"]),
    ]
