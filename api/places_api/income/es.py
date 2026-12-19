"""Spain: the employee's Social Security and the state and autonomous-community IRPF. Numbers: ``data/law/es.json``.

Social Security is charged on pay spread over twelve months, up to the monthly contribution cap: common contingencies,
unemployment (open-ended contract), vocational training and the MEI levy, each at its employee rate; pay above the
cap carries the progressive solidarity contribution. The IRPF taxable base is the pay less Social Security less the
€2,000 "other expenses" (art. 19.2 LIRPF), less the art. 20 reduction for low earnings (never below zero). Each scale
(the state's, the community's) is applied to the base and the same scale applied to its own personal allowance is
subtracted (never below zero). The 2026 low-pay tax credit (RDL 5/2026) comes off the sum of the two, up to that sum.

Not encoded, for pay outside the project's single earner: the minimum contribution base per professional group
(€1,424.40 to €1,989.30 a month in 2026; pay below the legal minimum wage is not a lawful employment and is charged
at its own rate here); the higher unemployment rate of fixed-term contracts (the person is open-ended); the
increases of the personal allowance with age and the family allowances (the person is 27 and single); regional
deductions that need a family situation or spending (rent, births, studies); the IRPF savings scale (the person has
no savings income). There is no separate health payment: the 4.70% common-contingencies rate is not named as a
health share, so ``health`` is not a layer; pension plans are voluntary, so B has no lines.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B")


def work_reduction(net_income: float, year: dict[str, Any]) -> float:
    """The art. 20 LIRPF reduction for low net earnings from work.

    Parameters
    ----------
    net_income:
        The net income from work (pay less Social Security less the other expenses), in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The full reduction up to its first limit; falling at the first rate to the second limit; falling at the second
        rate to its end; zero above.

    Raises
    ------
    KeyError
        The table lacks a ``work_reduction`` field.
    """
    r = year["work_reduction"]
    if net_income <= r["full_up_to"]:
        return float(r["full"])
    if net_income <= r["first_up_to"]:
        return r["full"] - r["first_rate"] * (net_income - r["full_up_to"])
    if net_income < r["second_up_to"]:
        return r["second_base"] - r["second_rate"] * (net_income - r["first_up_to"])
    return 0.0


def low_pay_credit(gross: float, year: dict[str, Any]) -> float:
    """The 2026 tax credit that keeps the minimum wage out of IRPF (RDL 5/2026).

    Parameters
    ----------
    gross:
        The gross pay from work, in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The full amount up to the minimum wage; then falling by the taper rate per euro above it, to zero.

    Raises
    ------
    KeyError
        The table lacks a ``low_pay_credit`` field.
    """
    c = year["low_pay_credit"]
    return max(0.0, c["amount"] - c["taper_rate"] * max(0.0, gross - c["full_up_to"]))


def scale_tax(base: float, allowance: float, table: list[list[float | None]]) -> float:
    """The tax of one IRPF scale on the base, less the same scale on the personal allowance.

    Parameters
    ----------
    base:
        The general taxable base, in EUR.
    allowance:
        The personal allowance of this scale (the state's or the community's own).
    table:
        ``[[upper, rate], ...]`` bands of the scale.

    Returns
    -------
    float
        ``scale(base) - scale(allowance)``, never below zero.

    Raises
    ------
    ValueError
        The bands are not in rising order.
    """
    return max(0.0, bands(base, table) - bands(allowance, table))


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Spanish employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/es.json``.
    place:
        The place's parameters: ``region`` (a key of the table's ``regions``).

    Returns
    -------
    list[Line]
        The Social Security contributions, the state and the community IRPF, and the low-pay tax credit (a negative
        amount, up to the IRPF) (A). No B lines: pension plans are voluntary.

    Raises
    ------
    KeyError
        The table or the place lacks a field the law needs.
    """
    ss = year["social_security"]
    src = year["sources"]
    region = year["regions"][place["region"]]
    monthly = gross / 12
    base = min(monthly, ss["monthly_cap"]) * 12
    common = base * ss["common_contingencies"]
    unemployment = base * ss["unemployment"]
    training = base * ss["vocational_training"]
    mei = base * ss["mei"]
    solidarity = bands(monthly, ss["solidarity_monthly"]) * 12
    contributions = common + unemployment + training + mei + solidarity
    net_income = max(0.0, gross - contributions - year["other_expenses"])
    taxable = max(0.0, net_income - work_reduction(net_income, year))
    state = scale_tax(taxable, year["state"]["allowance"], year["state"]["bands"])
    community = scale_tax(taxable, region["allowance"], region["bands"])
    credit = min(low_pay_credit(gross, year), state + community)
    ss_src = src["social_security"]
    lines = [
        Line("A", "Social Security: common contingencies (employee 4.70%)", common, ss_src),
        Line("A", "Social Security: unemployment (employee 1.55%)", unemployment, ss_src),
        Line("A", "Social Security: vocational training (employee 0.10%)", training, ss_src),
        Line("A", "Social Security: MEI intergenerational equity levy (employee 0.15%)", mei, ss_src),
        Line("A", "Social Security: solidarity contribution above the cap", solidarity, ss_src),
        Line("A", "IRPF, state scale", state, src["state_scale"]),
        Line("A", f"IRPF, autonomous-community scale ({region['name']})", community,
             src["valencia"] if place["region"] == "valencia" else src["regional"]),
    ]
    if credit > 0:
        lines.append(Line("A", "Deduction for earnings from work (RDL 5/2026)", -credit, src["low_pay_credit"]))
    return lines
