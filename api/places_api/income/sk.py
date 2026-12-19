"""Slovakia: income tax on employment income, employee social insurance, and the employee's health insurance.
Numbers: ``data/law/sk.json``.

The tax base is gross pay less the employee's social and health contributions. The tax-free part of the base depends on
the subsistence minimum: a fixed multiple up to a threshold, then a multiple less one third of the base, falling to zero.
The bands are multiples of the subsistence minimum (19%, 25%, 30%, 35%). Social insurance is charged up to a monthly
maximum assessment base; health insurance has no cap and is its own layer. The second pension pillar is paid out of the
old-age contribution, so ``B`` has no lines. There is no local income tax.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B", "health")

MONTHS = 12


def social(gross: float, year: dict[str, Any]) -> float:
    """Employee social insurance for the year.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR, paid evenly over twelve months.
    year:
        The year's table.

    Returns
    -------
    float
        The sum of the employee rates on the year's pay, capped at twelve times the monthly maximum assessment base.

    Raises
    ------
    KeyError
        The table lacks ``social``.
    """
    s = year["social"]
    return sum(s["rates"].values()) * min(gross, s["max_base_monthly"] * MONTHS)


def health(gross: float, year: dict[str, Any]) -> float:
    """Employee health insurance for the year.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The employee rate on the whole pay (no cap).

    Raises
    ------
    KeyError
        The table lacks ``health``.
    """
    return year["health"]["employee_rate"] * gross


def tax_free(base: float, year: dict[str, Any]) -> float:
    """The tax-free part of the tax base.

    Parameters
    ----------
    base:
        The tax base (pay less the employee's social and health contributions) in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The fixed multiple of the subsistence minimum up to the threshold; above it the other multiple less one third of the
        base, never below zero.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    minimum = year["subsistence_minimum_monthly"]
    f = year["tax_free"]
    if base <= f["low_to"] * minimum:
        return f["low_multiple"] * minimum
    return max(0.0, f["high_multiple"] * minimum - base / f["high_divisor"])


def income_tax(gross: float, year: dict[str, Any]) -> float:
    """Income tax for the year.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The progressive tax on the base after the tax-free part, never below zero.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    minimum = year["subsistence_minimum_monthly"]
    base = gross - social(gross, year) - health(gross, year)
    table = [[None if hi is None else hi * minimum, rate] for hi, rate in year["bands_in_subsistence_minimums"]]
    return bands(max(0.0, base - tax_free(base, year)), table)


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Slovak employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/sk.json``.
    place:
        The place's parameters (none: the law is national and there is no municipal income tax).

    Returns
    -------
    list[Line]
        Income tax and employee social insurance (A), no B line, the employee's health insurance (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    return [
        Line("A", "Income tax (daň z príjmov)", income_tax(gross, year), src["income_tax"]),
        Line("A", "Social insurance, employee (sickness, old-age, disability, unemployment)", social(gross, year),
             src["social"]),
        Line("health", "Health insurance, employee 5%", health(gross, year), src["health"]),
    ]
