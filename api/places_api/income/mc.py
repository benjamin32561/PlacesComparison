"""Monaco: employee social contributions (CAR basic pension, unemployment insurance) and the CMRC complementary
pension, for a resident who is not a French national (no personal income tax). Numbers: ``data/law/mc.json``.

Contributions are monthly (each monthly amount rounded to the cent), on pay taken as even over the year. The CAR (6.85%) is charged up to its monthly ceiling;
unemployment insurance (2.40%) up to four times the French social-security ceiling. The CMRC complementary pension
charges the employee 40% of the total rate on tranche A (up to its ceiling) and on tranche B (from there to eight
times the tranche-A ceiling). The CAR and CMRC ceilings change on 1 October, so the year is split into periods. The
CCSS health contribution is employer-only, so ``health`` is not a layer here.

Across the range of pay: the CAR stops at its ceiling, unemployment insurance at four times the French ceiling, the
CMRC tranche B at eight times the tranche-A ceiling. Monaco has no low-pay reduction or credit for the employee's
share that was found on the Caisses Sociales pages. Not encoded: French nationals (taxed under the 1963 convention),
and the employer's occupational-accident premium and employer shares (not the employee's bill).
"""

from __future__ import annotations

from typing import Any

from .core import Line, between

LAYERS = ("A", "B")


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Monaco employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/mc.json``.
    place:
        The place's parameters (none: Monaco has one place).

    Returns
    -------
    list[Line]
        CAR and unemployment insurance (A), the CMRC complementary pension (B).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    total_months = float(year["months"])
    monthly = gross / total_months
    car_rate = float(year["car_employee_rate"])
    cmrc = year["cmrc"]
    share = float(cmrc["employee_share"])
    upper_ceilings = float(cmrc["tranche_b_upper_ceilings"])
    car = comp = 0.0
    for p in year["periods"]:
        n = float(p["months"])
        ceiling = float(p["cmrc_ceiling"])
        car += n * round(between(monthly, car_rate, 0.0, float(p["car_ceiling"])), 2)
        comp += n * (round(between(monthly, float(cmrc["tranche_a_rate"]) * share, 0.0, ceiling), 2)
                     + round(between(monthly, float(cmrc["tranche_b_rate"]) * share, ceiling, ceiling * upper_ceilings), 2))
    un = year["unemployment"]
    unemployment = total_months * round(between(monthly, float(un["employee_rate"]), 0.0, float(un["monthly_ceiling"])), 2)
    return [
        Line("A", "CAR retirement pension, employee share", car, src["car"]),
        Line("A", "Unemployment insurance, employee share", unemployment, src["unemployment"]),
        Line("B", "CMRC complementary pension, employee 40% share", comp, src["cmrc"]),
    ]
