"""Croatia: the annual income tax at the city's rates and the employee's pension contributions (pillar I and pillar II).
Numbers: ``data/law/hr.json``.

The tax base is the salary minus the employee's pension contributions and the basic personal allowance (EUR 600 for each
month). The city sets a lower rate up to EUR 60,000 of base and a higher rate above it (Zakon o porezu na dohodak art. 19,
19.a); there is no separate surtax. A person aged 26 to 30 has the tax on the part of the base taxed at the lower rate cut
by 50% (art. 46(2)), a person up to 25 by 100%. Pension contributions are charged on the monthly pay held between the
minimum base (EUR 757.34, for full-time work) and the maximum base (EUR 11,958), the year treated as twelve equal months;
a person paid less than the minimum still pays the contributions on it: pillar I (generational solidarity, 15%) is part of ``A`` with the income tax;
pillar II (the employee's own capitalised account, 5%) is ``B``. Health insurance is paid by the employer only, so
``health`` is not a layer here.

Not encoded: the part-time and other special contribution bases, dependants and the personal allowance increases, the
tax reductions for the least-developed areas and for returning citizens, and the pensioner's tax reduction.
"""

from __future__ import annotations

from typing import Any

from .core import Line

LAYERS = ("A", "B")

MONTHS = 12


def youth_share(year: dict[str, Any]) -> float:
    """The share of the lower-rate tax that the person's age takes off.

    Parameters
    ----------
    year:
        The year's table: ``youth_reduction`` with the person's ``age`` and ``bands`` of ``[oldest age, share]``.

    Returns
    -------
    float
        The share of the lower-rate tax removed (the first band whose oldest age is at least the person's), 0 when none.

    Raises
    ------
    KeyError
        The table lacks ``youth_reduction``.
    """
    youth = year["youth_reduction"]
    for oldest, share in youth["bands"]:
        if youth["age"] <= oldest:
            return float(share)
    return 0.0


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Croatian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/hr.json``.
    place:
        The place's parameters: ``lower_rate`` and ``higher_rate``, the city's income-tax rates.

    Returns
    -------
    list[Line]
        Income tax and pillar I (A), pillar II (B).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs, or the place has no city rates.
    """
    src = year["sources"]
    pension = year["pension"]
    base = min(max(gross, pension["min_monthly_base"] * MONTHS), pension["max_monthly_base"] * MONTHS)
    pillar_1 = base * pension["pillar_1_rate"]
    pillar_2 = base * pension["pillar_2_rate"]
    taxable = max(0.0, gross - pillar_1 - pillar_2 - year["personal_allowance_monthly"] * MONTHS)
    lower = min(taxable, year["lower_rate_limit"]) * place["lower_rate"]
    higher = max(0.0, taxable - year["lower_rate_limit"]) * place["higher_rate"]
    tax = lower + higher - youth_share(year) * lower
    return [
        Line("A", "Income tax (annual, city rates)", tax, src["income_tax"]),
        Line("A", "Pension contribution, pillar I (generational solidarity)", pillar_1, src["pension"]),
        Line("B", "Pension contribution, pillar II (individual capitalised savings)", pillar_2, src["pillar_2"]),
    ]
