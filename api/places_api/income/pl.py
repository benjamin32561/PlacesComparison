"""Poland: personal income tax (PIT), the employee's ZUS pension, disability and sickness contributions, the 9% health
contribution, and the employee's basic PPK contribution. Numbers: ``data/law/pl.json``.

The ZUS pension and disability contributions are charged on pay up to the yearly cap (30 times the forecast average
wage); the sickness contribution has no cap. The health contribution is 9% of pay less those three contributions and is
not deductible from PIT, so it is its own layer. PIT is the scale (12% to the threshold, 32% above) less the
tax-reducing amount, on pay plus the employer's PPK payment (taxable pay) less the social contributions and the yearly
work costs. The employee's basic PPK contribution is a percentage of pay into the employee's own account (layer ``B``).
There is no local income tax.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands, between

LAYERS = ("A", "B", "health")


def social(gross: float, year: dict[str, Any]) -> tuple[float, float, float]:
    """The employee's ZUS contributions for the year.

    Parameters
    ----------
    gross:
        Yearly gross pay in PLN.
    year:
        The year's table.

    Returns
    -------
    tuple[float, float, float]
        Pension, disability and sickness contributions, each rounded to the grosz.

    Raises
    ------
    KeyError
        The table lacks ``social``.
    """
    s = year["social"]
    pension = round(between(gross, s["pension_rate"], 0.0, s["cap"]), 2)
    disability = round(between(gross, s["disability_rate"], 0.0, s["cap"]), 2)
    sickness = round(gross * s["sickness_rate"], 2)
    return pension, disability, sickness


def health(gross: float, year: dict[str, Any]) -> float:
    """The health contribution.

    Parameters
    ----------
    gross:
        Yearly gross pay in PLN.
    year:
        The year's table.

    Returns
    -------
    float
        The health rate on pay less the employee's pension, disability and sickness contributions, rounded to the grosz.

    Raises
    ------
    KeyError
        The table lacks ``health`` or ``social``.
    """
    return round((gross - sum(social(gross, year))) * year["health"]["rate"], 2)


def pit(gross: float, year: dict[str, Any]) -> float:
    """Personal income tax on the scale.

    Parameters
    ----------
    gross:
        Yearly gross pay in PLN.
    year:
        The year's table.

    Returns
    -------
    float
        The scale tax on the base less the tax-reducing amount, never below zero. The base is pay plus the employer's PPK
        payment less the social contributions and the work costs, rounded to whole zloty.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    p = year["pit"]
    base = gross + gross * year["ppk"]["employer_rate"] - sum(social(gross, year)) - p["work_costs"]
    base = round(max(0.0, base) / p["base_rounding"]) * p["base_rounding"]
    return max(0.0, bands(base, p["bands"]) - p["tax_reducing_amount"])


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Polish employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in PLN.
    year:
        The year's table from ``data/law/pl.json``.
    place:
        The place's parameters (none: the law is national).

    Returns
    -------
    list[Line]
        PIT and the ZUS contributions (A), the PPK basic contribution (B), the health contribution (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    pension, disability, sickness = social(gross, year)
    return [
        Line("A", "Personal income tax (PIT)", pit(gross, year), src["pit"]),
        Line("A", "ZUS pension contribution, employee", pension, src["social"]),
        Line("A", "ZUS disability contribution, employee", disability, src["social"]),
        Line("A", "ZUS sickness contribution, employee", sickness, src["social"]),
        Line("B", "PPK basic contribution, employee", gross * year["ppk"]["employee_rate"], src["ppk"]),
        Line("health", "Health contribution (składka zdrowotna)", health(gross, year), src["health"]),
    ]
