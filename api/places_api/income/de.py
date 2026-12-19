"""Germany: income tax (EStG §32a) with the solidarity surcharge, the employee's pension, unemployment and long-term-care
contributions, and statutory health insurance. Numbers: ``data/law/de.json``.

Income tax is an annual assessment on the taxable income: gross pay less the employee allowance, the special-expense
allowance, the pension contributions and the health, care and (above a cap) unemployment contributions. The taxable
income is rounded down to the whole euro and the tariff's result down to the whole euro (§32a(1)). The solidarity
surcharge is 5.5% of the income tax, charged only above the exemption limit and then at most 11.9% of the excess over it;
fractions of a cent are dropped (SolzG §4). Pension and unemployment contributions run up to the pension ceiling, health
and care up to the lower health ceiling. Church tax is not modelled. ``health`` (the employee's half of the general rate
plus half of the average additional contribution) is its own layer and never part of ``A``; care insurance (with the
childless surcharge) is in ``A``.

Low pay, with the pay read as 12 equal months: up to the Geringfügigkeitsgrenze (a Minijob) the employee pays no income
tax (the employer pays the flat tax), no health, unemployment or care contribution, and only the employee's pension share of 3.6%
(18.6% less the employer's flat 15%, on a base of at least EUR 175 a month; the right to opt out is not modelled). From
there to EUR 2,000 a month (Übergangsbereich) the employee's contributions run on a reduced base (``contributions``). Not
modelled: church tax, the employer's shares, uneven monthly pay, several jobs, the §10(3) pension deduction cap (never
reached).
"""

from __future__ import annotations

import math
from typing import Any

from .core import Line, between

LAYERS = ("A", "B", "health")


def tariff(zve: float, year: dict[str, Any]) -> float:
    """The tariff income tax of EStG §32a(1) on a taxable income.

    Parameters
    ----------
    zve:
        Taxable income in EUR (rounded down to a whole euro inside).
    year:
        The year's table.

    Returns
    -------
    float
        The tax, rounded down to a whole euro; zero up to the basic allowance.

    Raises
    ------
    KeyError
        The table lacks a ``tariff`` field.
    """
    t = year["tariff"]
    x = math.floor(zve)
    if x <= t["basic_allowance"]:
        return 0.0
    if x <= t["zone2_upper"]:
        y = (x - t["basic_allowance"]) / 10000
        tax = (t["zone2"][0] * y + t["zone2"][1]) * y
    elif x <= t["zone3_upper"]:
        z = (x - t["zone2_upper"]) / 10000
        tax = (t["zone3"][0] * z + t["zone3"][1]) * z + t["zone3"][2]
    elif x <= t["zone4_upper"]:
        tax = t["zone4"][0] * x - t["zone4"][1]
    else:
        tax = t["zone5"][0] * x - t["zone5"][1]
    return float(math.floor(tax))


def solidarity(tax: float, year: dict[str, Any]) -> float:
    """The solidarity surcharge on an income tax.

    Parameters
    ----------
    tax:
        The income tax in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        5.5% of the tax, but at most 11.9% of the tax above the exemption limit, and nothing at or below the limit;
        fractions of a cent dropped.

    Raises
    ------
    KeyError
        The table lacks ``solidarity``.
    """
    s = year["solidarity"]
    if tax <= s["exemption"]:
        return 0.0
    amount = min(tax * s["rate"], (tax - s["exemption"]) * s["mitigation_rate"])
    return math.floor(amount * 100 + 1e-6) / 100


def contributions(gross: float, year: dict[str, Any], place: dict[str, Any]) -> tuple[float, float, float, float]:
    """The employee's yearly pension, unemployment, care and health contributions on a pay above the Minijob limit.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR, paid in 12 equal months.
    year:
        The year's table.
    place:
        The place's parameters (``care_employee_extra``).

    Returns
    -------
    tuple[float, float, float, float]
        Pension, unemployment, care (with the childless surcharge) and health, in that order. Up to the Übergangsbereich
        limit the employee's share runs on the reduced base ``2000 / (2000 - G) * (AE - G)`` (G the Minijob limit, AE the
        monthly pay) and the childless care surcharge on the reduced total base ``F * G + (2000 / (2000 - G) - G /
        (2000 - G) * F) * (AE - G)`` (SGB IV §20(2a)); above it the pay itself, up to the ceilings.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    months = year["months"]
    monthly = gross / months
    care = year["care"]
    h = year["health"]
    upper = year["transition_zone"]["upper_monthly"]
    if monthly <= upper:
        g = year["minijob"]["limit_monthly"]
        f = year["transition_zone"]["factor_f"]
        base = upper / (upper - g) * (monthly - g) * months
        total_base = (f * g + (upper / (upper - g) - g / (upper - g) * f) * (monthly - g)) * months
        care_c = (care["employee_rate"] + place.get("care_employee_extra", 0.0)) * base + care["childless_surcharge"] * total_base
        return (year["pension"]["employee_rate"] * base, year["unemployment"]["employee_rate"] * base, care_c,
                (h["employee_rate"] + h["average_additional_employee_rate"]) * base)
    care_rate = care["employee_rate"] + care["childless_surcharge"] + place.get("care_employee_extra", 0.0)
    return (between(gross, year["pension"]["employee_rate"], 0.0, year["pension"]["ceiling"]),
            between(gross, year["unemployment"]["employee_rate"], 0.0, year["unemployment"]["ceiling"]),
            between(gross, care_rate, 0.0, care["ceiling"]),
            between(gross, h["employee_rate"] + h["average_additional_employee_rate"], 0.0, h["ceiling"]))


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a German employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/de.json``.
    place:
        The place's parameters: ``care_employee_extra`` is the extra share of the care contribution the employee bears
        alone in Saxony (SGB XI §58(3)); absent elsewhere.

    Returns
    -------
    list[Line]
        Income tax, solidarity surcharge, pension, unemployment and care contributions (A); no B; statutory health
        insurance with the average additional contribution (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    months = year["months"]
    monthly = gross / months
    mini = year["minijob"]
    if monthly <= mini["limit_monthly"]:
        total_rate = 2 * year["pension"]["employee_rate"]
        own = (total_rate * max(monthly, mini["pension_minimum_base_monthly"])
               - mini["employer_pension_rate"] * monthly) * months
        return [Line("A", "Pension insurance in a Minijob, employee's own share (the employer pays the flat tax)", own,
                     src["minijob"])]
    pension_c, unemployment_c, care_c, health_c = contributions(gross, year, place)

    allowance = min(gross, year["employee_allowance"])
    health_care = health_c * (1 - year["sick_pay_reduction"]) + care_c
    provision = max(health_care, min(year["provision_cap"], health_care + unemployment_c))
    zve = max(0.0, gross - allowance - year["special_expense_allowance"] - pension_c - provision)
    income_tax = tariff(zve, year)
    return [
        Line("A", "Income tax (Einkommensteuer)", income_tax, src["income_tax"]),
        Line("A", "Solidarity surcharge (Solidaritätszuschlag)", solidarity(income_tax, year), src["solidarity"]),
        Line("A", "Pension insurance, employee share", pension_c, src["pension_unemployment"]),
        Line("A", "Unemployment insurance, employee share", unemployment_c, src["pension_unemployment"]),
        Line("A", "Long-term-care insurance, employee share with the childless surcharge", care_c, src["care"]),
        Line("health", "Statutory health insurance, employee half of the general rate plus half of the average additional "
             "contribution", health_c, src["health"]),
    ]
