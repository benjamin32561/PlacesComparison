"""Italy: INPS employee contribution, IRPEF with the employee tax credits, and the regional and municipal IRPEF
surcharges. Numbers: ``data/law/it.json``.

The INPS employee pension contribution (IVS) is a flat rate up to the annual ceiling, plus an extra 1% on the pay
above the first pensionable band (up to the same ceiling). The income that IRPEF, the regional surcharge and the
municipal surcharge are charged on is the gross pay less that contribution (it is a deductible charge). IRPEF is
charged by bands, less the tax credit for employees (art. 13 TUIR) and, between €20,000 and €40,000 of income, the
further credit of L. 207/2024; a credit cannot take the tax below zero. The regional surcharge is charged by bands on
the same income; the municipal surcharge is charged by bands on the whole income, but not at all when the income is at
or below the comune's exemption threshold. Both surcharges are not reduced by the credits.

Two cash supplements of L. 207/2024 and DL 3/2020 exist for low pay and are encoded: the tax-free "somma" of the
cuneo fiscale (7.1% / 5.3% / 4.8% of income up to €20,000) and the "trattamento integrativo" (€1,200 for income up to
€15,000 when the gross tax exceeds the employee credit less €75). The employer pays them in the pay packet, so they
are lines that reduce A; the engine keeps A at zero or above (``core.floored``).

Not encoded, for pay or income outside the project's single earner: the minimum daily INPS contribution base (the
"minimale", €58.13 a day in 2026) and the employee credit's minimum for part-year or fixed-term work; the
trattamento integrativo for income between €15,000 and €28,000 (it needs deductions beyond the employee credit, which
this person has none of); the sterilisation of the 2026 second-rate cut above €200,000 (it only removes €440 from
deductible expenses, which this person has none of); family credits and the regional exemptions that depend on
family members. There is no income-based health payment, so ``health`` is not a layer; no statute sets an employee
pension minimum beyond INPS, so B has no lines (the module still declares the layer: the law forces nothing).
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands, between

LAYERS = ("A", "B")


def inps_contribution(gross: float, year: dict[str, Any]) -> float:
    """The INPS employee pension contribution (IVS) on a year's pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The IVS rate up to the annual ceiling, plus the additional rate on the pay between the first pensionable band
        and the ceiling.

    Raises
    ------
    KeyError
        The table lacks an ``inps`` field.
    """
    inps = year["inps"]
    ceiling = float(inps["ceiling"])
    return (between(gross, inps["ivs_rate"], 0.0, ceiling)
            + between(gross, inps["additional_rate"], float(inps["additional_from"]), ceiling))


def employee_credit(income: float, year: dict[str, Any]) -> float:
    """The tax credit for employees (art. 13 TUIR) for a full year of work.

    Parameters
    ----------
    income:
        The income IRPEF is charged on (gross pay less the INPS contribution), in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The full credit up to its first limit; then the middle formula down to its limit; then the top formula down to
        zero at its limit. Zero above the top limit.

    Raises
    ------
    KeyError
        The table lacks an ``employee_credit`` field.
    """
    c = year["employee_credit"]
    if income <= c["full_up_to"]:
        return float(c["full"])
    if income <= c["middle_up_to"]:
        return c["middle_base"] + c["middle_extra"] * (c["middle_up_to"] - income) / c["middle_span"]
    if income <= c["top_up_to"]:
        return c["top_base"] * (c["top_up_to"] - income) / c["top_span"]
    return 0.0


def further_credit(income: float, year: dict[str, Any]) -> float:
    """The further tax credit for income between €20,000 and €40,000 (L. 207/2024).

    Parameters
    ----------
    income:
        The income IRPEF is charged on, in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        Zero at or below the lower limit; the flat amount up to its flat limit; then falling to zero at its end; zero
        beyond.

    Raises
    ------
    KeyError
        The table lacks a ``further_credit`` field.
    """
    c = year["further_credit"]
    if income <= c["from"] or income >= c["zero_at"]:
        return 0.0
    if income <= c["flat_up_to"]:
        return float(c["amount"])
    return c["amount"] * (c["zero_at"] - income) / (c["zero_at"] - c["flat_up_to"])


def cuneo_sum(income: float, year: dict[str, Any]) -> float:
    """The tax-free sum of the cuneo fiscale cut (L. 207/2024) paid to employees with income up to €20,000.

    Parameters
    ----------
    income:
        The income IRPEF is charged on, in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The rate of the band the income falls in, times the whole income; zero above the last band.

    Raises
    ------
    KeyError
        The table lacks a ``cuneo_sum`` field.
    """
    for upper, rate in year["cuneo_sum"]["bands"]:
        if income <= upper:
            return income * float(rate)
    return 0.0


def integrative_treatment(income: float, gross_tax: float, credit: float, year: dict[str, Any]) -> float:
    """The "trattamento integrativo" (DL 3/2020) for income up to €15,000.

    Parameters
    ----------
    income:
        The income IRPEF is charged on, in EUR.
    gross_tax:
        IRPEF before any credit.
    credit:
        The employee credit (art. 13) for this income.
    year:
        The year's table.

    Returns
    -------
    float
        The yearly amount when the income is within the limit and the gross tax exceeds the employee credit less the
        margin; otherwise zero.

    Raises
    ------
    KeyError
        The table lacks an ``integrative_treatment`` field.
    """
    t = year["integrative_treatment"]
    if income <= t["income_up_to"] and gross_tax > credit - t["margin"]:
        return float(t["amount"])
    return 0.0


def surcharge(income: float, table: list[list[float | None]], exemption: float = 0.0) -> float:
    """A regional or municipal IRPEF surcharge.

    Parameters
    ----------
    income:
        The income IRPEF is charged on, in EUR.
    table:
        ``[[upper, rate], ...]`` bands of the surcharge, charged progressively.
    exemption:
        Income at or below this is not charged; above it the whole income is.

    Returns
    -------
    float
        The surcharge.

    Raises
    ------
    ValueError
        The bands are not in rising order.
    """
    if income <= exemption:
        return 0.0
    return bands(income, table)


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from an Italian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/it.json``.
    place:
        The place's parameters: ``region`` (a key of the table's ``regional``) and ``municipal`` (``name``, ``bands``,
        ``exemption``, ``source``).

    Returns
    -------
    list[Line]
        INPS, IRPEF after the employee credits, the regional and the municipal surcharge, and the two low-pay cash
        supplements (negative amounts) (A). No B lines: the law forces no employee pension
        beyond INPS.

    Raises
    ------
    KeyError
        The table or the place lacks a field the law needs.
    """
    src = year["sources"]
    region = year["regional"][place["region"]]
    muni = place["municipal"]
    inps = inps_contribution(gross, year)
    income = max(0.0, gross - inps)
    gross_tax = bands(income, year["irpef_bands"])
    art13 = employee_credit(income, year)
    irpef = max(0.0, gross_tax - art13 - further_credit(income, year))
    regional = surcharge(income, region["bands"])
    municipal = surcharge(income, muni["bands"], muni["exemption"])
    cuneo = cuneo_sum(income, year)
    integrative = integrative_treatment(income, gross_tax, art13, year)
    lines = [
        Line("A", "INPS employee pension contribution (IVS)", inps, src["inps"]),
        Line("A", "IRPEF (national income tax, after the employee tax credits)", irpef, src["income_tax"]),
        Line("A", f"Regional IRPEF surcharge ({region['name']})", regional, src["regional"]),
        Line("A", f"Municipal IRPEF surcharge ({muni['name']})", municipal, muni["source"]),
    ]
    if cuneo > 0:
        lines.append(Line("A", "Cuneo fiscale tax-free sum (L. 207/2024), paid in the pay packet", -cuneo, src["low_pay"]))
    if integrative > 0:
        lines.append(Line("A", "Trattamento integrativo (DL 3/2020), paid in the pay packet", -integrative, src["low_pay"]))
    return lines
