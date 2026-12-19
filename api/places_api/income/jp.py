"""Japan: national income tax with the 2.1% special reconstruction surtax, resident tax (income levy and per-capita levies),
employees' pension insurance, employment insurance, the child and child-rearing support levy, and health insurance.
Numbers: ``data/law/jp.json``.

The person earns twelve equal monthly salaries and no bonus. Social insurance is charged on the standard monthly
remuneration grade of the monthly pay (Kyokai Kenpo table of 50 grades): health insurance and the support levy on the
grade itself, pension on the grade held between JPY 88,000 and JPY 650,000, each at half the total rate for the employee,
the employee half rounded by the 50-sen rule; employment insurance on the pay itself. The health rate changes in March.
Income tax: salary income is the pay minus the employment income deduction (zero below JPY 741,000, the JPY 740,000 minimum
up to the table's special range, then the legal table), taxable income is that minus the social insurance paid and the
basic deduction (which shrinks with income and is nil above JPY 25M), the progressive bands then the 2.1% surtax with the
total rounded down to JPY 100; the minimum tax on income above JPY 330M applies when it exceeds the normal tax (it never
does for salary alone, but is computed). Resident tax uses the same salary income and social insurance, its own basic
deduction, the 10% income levy split between municipality and prefecture, the adjustment credit, and the per-capita
levies (all of them nil when the income is at or below the non-taxable limit). ``A`` is income tax, the surtax, resident
tax, pension, employment insurance and the support levy; ``health`` is the health insurance premium only.

Not encoded (the module is for a single employee with no dependants): dependant and spouse deductions, life insurance and
other deductions, tax credits, bonuses, the long-term-care premium from age 40, the cities' low-income adjustment of the
income levy just above the non-taxable limit, and the special rounding of income from part-time work below JPY 741,000.
"""

from __future__ import annotations

import math
from typing import Any

from .core import Line, bands

LAYERS = ("A", "B", "health")  # B has no lines: no statute makes the employee pay into a fund of their own

EPSILON = 1e-6


def half_down(amount: float) -> int:
    """Round by the 50-sen rule used for the employee's half of a premium: 50 sen or less down, above 50 sen up.

    Parameters
    ----------
    amount:
        An amount in yen with a possible fraction.

    Returns
    -------
    int
        The whole-yen amount.

    Raises
    ------
    This function does not raise.
    """
    return math.ceil(round(amount, 6) - 0.5)


def step(value: float, table: list[list[float | None]]) -> float:
    """The value of the first tier whose upper limit is not below the amount.

    Parameters
    ----------
    value:
        The amount that selects a tier.
    table:
        ``[[upper, result], ...]`` in rising order, the last upper limit None.

    Returns
    -------
    float
        The tier's result.

    Raises
    ------
    ValueError
        The table has no open-ended last tier and the amount is above all limits.
    """
    for upper, result in table:
        if upper is None or value <= upper:
            return float(result)
    raise ValueError(f"{value} is above every tier")


def salary_income(gross: float, law: dict[str, Any]) -> float:
    """Salary income: the pay minus the employment income deduction.

    Parameters
    ----------
    gross:
        Yearly salary in JPY.
    law:
        The ``employment_income`` table.

    Returns
    -------
    float
        Zero below the zero threshold; the pay less the minimum deduction up to the special range; the legal table's value
        for the specified incomes; then ``A × 2.8 − 80,000`` and ``A × 3.2 − 440,000`` where ``A`` is a quarter of the pay
        cut to JPY 1,000; ``pay × 0.9 − 1,100,000``; and the pay less the JPY 1,950,000 cap.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    if gross < law["zero_below"]:
        return 0.0
    if gross < law["flat_deduction_below"]:
        return gross - law["flat_deduction"]
    special = [value for start, value in law["special_incomes"] if gross >= start]
    if gross < 2200000:
        return float(special[-1])
    if gross < law["rounded_bands_until"]:
        quarter = math.floor(gross / 4000) * 1000
        for upper, multiple, constant in law["rounded_bands"]:
            if gross < upper:
                return quarter * multiple + constant
    if gross < law["linear_until"]:
        multiple, constant = law["linear"]
        return gross * multiple + constant
    return gross - law["cap_deduction"]


def grade_standard(pay: float, grades: list[list[int]]) -> int:
    """The standard monthly remuneration of a monthly pay.

    Parameters
    ----------
    pay:
        The monthly pay in JPY.
    grades:
        ``[[standard, lower bound of pay], ...]`` in rising order.

    Returns
    -------
    int
        The standard of the last grade whose lower bound the pay reaches.

    Raises
    ------
    KeyError
        This function does not raise on valid input.
    """
    standard = grades[0][0]
    for value, lower in grades:
        if pay >= lower:
            standard = value
    return standard


def social_insurance(gross: float, year: dict[str, Any], place: dict[str, Any]) -> dict[str, float]:
    """The employee's social insurance premiums for the year.

    From April the health rate and the support levy rate are added, halved and rounded once (MHLW and Children and Families
    Agency Q&A of 12 February 2026, question 6); the levy alone is rounded by the same rule and the rest is the health
    premium.

    Parameters
    ----------
    gross:
        Yearly salary in JPY.
    year:
        The year's table.
    place:
        The place's parameters: ``health_rate`` is ``[rate of the earlier fiscal year, rate of the later one]``.

    Returns
    -------
    dict[str, float]
        ``health``, ``levy``, ``pension`` and ``employment``: the year's sums of the monthly employee shares.

    Raises
    ------
    KeyError
        The table or place lacks a field the law needs.
    """
    law = year["social_insurance"]
    pay = gross / law["months"]
    standard = grade_standard(pay, law["grades"])
    pension_standard = min(max(standard, law["pension_standard_min"]), law["pension_standard_max"])
    sums = {"health": 0.0, "levy": 0.0, "pension": 0.0, "employment": 0.0}
    for month in range(1, law["months"] + 1):
        rate = place["health_rate"][0 if month < law["health_rate_change_month"] else 1]
        if month >= law["support_levy_from_month"]:
            levy = half_down(standard * law["support_levy_rate"] / 2)
            combined = half_down(standard * (rate + law["support_levy_rate"]) / 2)
            sums["levy"] += levy
            sums["health"] += combined - levy
        else:
            sums["health"] += half_down(standard * rate / 2)
        sums["pension"] += half_down(pension_standard * law["pension_rate"] / 2)
        sums["employment"] += half_down(pay * step(month, law["employment_insurance"]))
    return sums


def income_tax(income: float, insurance: float, law: dict[str, Any]) -> tuple[float, float, float]:
    """The national income tax, the reconstruction surtax and the minimum-tax top-up.

    Parameters
    ----------
    income:
        Salary income (also the total income) in JPY.
    insurance:
        Social insurance paid in the year.
    law:
        The ``income_tax`` table.

    Returns
    -------
    tuple[float, float, float]
        The tax on the bands, the surtax (adjusted so that tax plus surtax is rounded down to JPY 100), and the
        high-income minimum-tax top-up.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    taxable = math.floor(max(0.0, income - insurance - step(income, law["basic_deduction"])) / 1000) * 1000
    base = math.floor(bands(taxable, law["bands"]) + EPSILON)
    surtax = math.floor(base * law["reconstruction_rate"] + EPSILON)
    total = math.floor((base + surtax) / 100) * 100
    minimum = law["high_income_minimum"]
    top_up = max(0.0, (income - minimum["threshold"]) * minimum["rate"] - total)
    return float(base), float(total - base), top_up


def resident_tax(income: float, insurance: float, law: dict[str, Any], place: dict[str, Any]) -> tuple[float, float]:
    """The resident tax of the year's income: the income levy and the per-capita levies.

    Parameters
    ----------
    income:
        Salary income (also the total income) in JPY.
    insurance:
        Social insurance paid in the year.
    law:
        The ``resident_tax`` table.
    place:
        The place's parameters: ``municipal_rate``, ``prefectural_rate`` and the two per-capita amounts.

    Returns
    -------
    tuple[float, float]
        The income levy (municipality plus prefecture, each rounded down to JPY 100) and the per-capita levies with the
        forest environment tax; both zero at or below the non-taxable limit.

    Raises
    ------
    KeyError
        The table or place lacks a field the law needs.
    """
    if income <= law["non_taxable_income_limit"]:
        return 0.0, 0.0
    taxable = math.floor(max(0.0, income - insurance - step(income, law["basic_deduction"])) / 1000) * 1000
    credit_law = law["adjustment_credit"]
    credit = 0.0
    if income <= credit_law["income_limit"] and taxable > 0:
        gap = credit_law["basic_deduction_difference"]
        if taxable <= credit_law["low_band_ceiling"]:
            credit = credit_law["credit_rate"] * min(gap, taxable)
        else:
            credit = credit_law["credit_rate"] * max(
                gap - (taxable - credit_law["low_band_ceiling"]), credit_law["minimum_difference"]
            )
    municipal, prefectural = place["municipal_rate"], place["prefectural_rate"]
    municipal_credit = credit * municipal / (municipal + prefectural)
    levy = 0.0
    for rate, share in ((municipal, municipal_credit), (prefectural, credit - municipal_credit)):
        levy += math.floor(max(0.0, taxable * rate - share) / 100 + EPSILON) * 100
    per_capita = place["municipal_per_capita"] + place["prefectural_per_capita"] + law["forest_environment_tax"]
    return float(levy), float(per_capita)


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Japanese employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in JPY (twelve equal monthly salaries).
    year:
        The year's table from ``data/law/jp.json``.
    place:
        The place's parameters: ``health_rate`` (two fiscal-year rates), the resident tax rates and per-capita levies.

    Returns
    -------
    list[Line]
        Income tax, reconstruction surtax, any minimum-tax top-up, resident tax, per-capita levies, pension, employment
        insurance and the support levy (A), the health insurance premium (health).

    Raises
    ------
    KeyError
        The year's table or the place lacks a field the law needs.
    """
    src = year["sources"]
    income = salary_income(gross, year["employment_income"])
    premiums = social_insurance(gross, year, place)
    insurance = sum(premiums.values())
    tax, surtax, top_up = income_tax(income, insurance, year["income_tax"])
    levy, per_capita = resident_tax(income, insurance, year["resident_tax"], place)
    lines = [
        Line("A", "Income tax (national)", tax, src["income_tax"]),
        Line("A", "Special reconstruction income tax (2.1%)", surtax, src["income_tax"]),
    ]
    if top_up:
        lines.append(Line("A", "Income tax on very high income (minimum tax)", top_up, src["high_income_minimum"]))
    lines += [
        Line("A", "Resident tax, income levy (municipal + prefectural)", levy, src["resident_tax"]),
        Line("A", "Resident tax, per-capita levies and forest environment tax", per_capita, place["per_capita_source"]),
        Line("A", "Employees' pension insurance (employee half)", premiums["pension"], src["pension_insurance"]),
        Line("A", "Employment insurance (employee)", premiums["employment"], src["employment_insurance"]),
        Line("A", "Child and child-rearing support levy (employee half)", premiums["levy"], src["support_levy"]),
        Line("health", "Health insurance, Kyokai Kenpo (employee half)", premiums["health"], src["health_insurance"]),
    ]
    return lines
