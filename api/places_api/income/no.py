"""Norway: tax on ordinary income, bracket tax (trinnskatt) and national insurance contribution (trygdeavgift).
Numbers: ``data/law/no.json``.

Ordinary income is gross pay less the minimum deduction (46%, capped) less the personal allowance, taxed at one combined
rate (state + municipality + county). Trinnskatt and trygdeavgift are charged on personal income, which for an employee
is the gross pay. Trygdeavgift starts at a lower limit and never exceeds 25% of the pay above it. The statutory
occupational pension minimum (OTP) is the employer's, so B is empty. Trygdeavgift funds health care among other benefits
but the law names no separate health share, so it stays in A and ``health`` is not a layer.

Not encoded (the law has them, the single earner does not use them): the skattebegrensningsregel for very low income, the
lower rates in the northern 'tiltakssone', the reduced trygdeavgift outside ages 17 to 69, and the minimum deduction of
NOK 4,000 for non-residents.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B")


def national_insurance(personal_income: float, table: dict[str, Any]) -> float:
    """The trygdeavgift (national insurance contribution) on a wage.

    Parameters
    ----------
    personal_income:
        Personal income (gross wage) in NOK.
    table:
        The year's ``national_insurance`` table: ``rate``, ``lower_limit`` and ``phase_in_rate``.

    Returns
    -------
    float
        Zero up to the lower limit, then the lesser of ``rate × income`` and ``phase_in_rate × (income − lower limit)``.

    Raises
    ------
    KeyError
        The table lacks a field the contribution needs.
    """
    full = float(table["rate"]) * personal_income
    phase = float(table["phase_in_rate"]) * max(0.0, personal_income - float(table["lower_limit"]))
    return min(full, phase)


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Norwegian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in NOK.
    year:
        The year's table from ``data/law/no.json``.
    place:
        The place's parameters (none: every place uses the national maxima for municipal and county tax).

    Returns
    -------
    list[Line]
        Tax on ordinary income, bracket tax and national insurance contribution (A); no B.

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    rates = year["ordinary_income_rate"]
    deduction = min(float(year["minimum_deduction"]["rate"]) * gross, float(year["minimum_deduction"]["max"]))
    ordinary = max(0.0, gross - deduction - float(year["personal_allowance"]))
    return [
        Line("A", "Skatt på alminnelig inntekt (state, municipal and county)", ordinary * sum(float(r) for r in rates.values()),
             src["ordinary_income"]),
        Line("A", "Trinnskatt (bracket tax)", bands(gross, year["bracket_tax"]), src["bracket_tax"]),
        Line("A", "Trygdeavgift (national insurance contribution)", national_insurance(gross, year["national_insurance"]),
             src["national_insurance"]),
    ]
