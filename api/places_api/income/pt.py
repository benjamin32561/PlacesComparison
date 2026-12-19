"""Portugal: the employee's Social Security and IRS. Numbers: ``data/law/pt.json``.

Social Security is 11% of all pay (no ceiling). The IRS taxable income is the pay less the specific deduction (art. 25
CIRS: the greater of 8.54 x the IAS and the Social Security paid, never more than the pay) less the abatement for the
minimum of existence (art. 70, for low pay). The scale (art. 68) is applied by the average-rate method of art. 68(2):
the part of the income up to the top of the band below the one it falls in is charged at that band's average rate, the
rest at the normal rate of its own band. The solidarity surcharge (art. 68-A) is added. The renter relief (art. 78-E)
and the general family expenses deduction (art. 78-B) come off the tax, never below zero; the person is a renter who
claims both in full. The municipality then returns to its residents the part of its 5% share of that tax (Lei 73/2013
art. 26) that it does not keep: that refund is a deduction from the tax, so a negative line.

Not encoded, for people outside the project's single earner: IRS Jovem (CIRS art. 12-B), a project decision; the
status of non-habitual residents and IFICI; dependants' deductions; health, education and other expense deductions
(the person claims none); the lower rates of the Autonomous Regions of the Azores and Madeira; the minimum of existence
for people whose other income exceeds its limits. There is no income-based health payment (the SNS is funded from
general taxation), so ``health`` is not a layer; Social Security is the state pool, so B has no lines.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B")


def irs_scale(taxable: float, table: list[list[float | None]]) -> float:
    """The IRS on a taxable income by the average-rate method of art. 68(2) CIRS.

    Parameters
    ----------
    taxable:
        The taxable income, in EUR.
    table:
        ``[[upper, normal rate, average rate at upper], ...]``: the art. 68 table, in rising order; the last band's
        upper limit and average rate are None.

    Returns
    -------
    float
        The income up to the top of the band below the one the income falls in, times that band's average rate, plus the
        rest times the normal rate of the band the income falls in.

    Raises
    ------
    ValueError
        The bands are not in rising order.
    """
    lower, average = 0.0, 0.0
    for upper, normal, avg in table:
        if upper is not None and upper < lower:
            raise ValueError(f"bands not rising at {upper}")
        if upper is None or taxable <= upper:
            return lower * average + (taxable - lower) * float(normal)
        lower, average = float(upper), float(avg)
    raise ValueError("the last band has an upper limit")


def specific_deduction(gross: float, social_security: float, year: dict[str, Any]) -> float:
    """The specific deduction of employment income (art. 25 CIRS).

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    social_security:
        The compulsory Social Security the employee paid.
    year:
        The year's table.

    Returns
    -------
    float
        The greater of 8.54 x the IAS and the Social Security paid, never more than the pay.

    Raises
    ------
    KeyError
        The table lacks ``specific_deduction_ias_multiple`` or ``ias``.
    """
    return min(gross, max(year["specific_deduction_ias_multiple"] * year["ias"], social_security))


def existence_abatement(gross: float, deduction: float, year: dict[str, Any]) -> float:
    """The abatement for the minimum of existence (art. 70 CIRS) for a person whose only income is this pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    deduction:
        The specific deduction.
    year:
        The year's table.

    Returns
    -------
    float
        Pay up to the reference value: the reference value less the specific deduction and the general-expenses limit
        divided by the first-band rate. Above it: the same, less 2.60 times the excess, down to the point ``L``; above
        ``L`` a further falling line. Zero above 2.2 x 14 x the IAS, never negative, never more than the pay less the
        specific deduction.

    Raises
    ------
    KeyError
        The table lacks a field the abatement needs.
    """
    m = year["existence_minimum"]
    ias = year["ias"]
    reference = max(m["reference_floor"], m["reference_ias_multiple"] * ias)
    if gross > m["no_abatement_above_ias_multiple"] * ias:
        return 0.0
    first_limit, first_rate = float(year["irs_table"][0][0]), float(year["irs_table"][0][1])
    expenses = m["general_expenses_limit"] / first_rate
    top = reference - expenses / m["third_divisor"] + first_limit / m["third_divisor"]
    if gross <= reference:
        amount = reference - (deduction + expenses)
    elif gross <= top:
        amount = reference - m["second_slope"] * (gross - reference) - (deduction + expenses)
    else:
        amount = top - first_limit - m["third_slope"] * (gross - top) - deduction
    return max(0.0, min(amount, gross - deduction))


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Portuguese employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/pt.json``.
    place:
        The place's parameters: ``municipality`` and ``keeps`` (the part of the IRS the municipality keeps, a fraction
        of the tax, at most the 5% share).

    Returns
    -------
    list[Line]
        Social Security, IRS after the deductions from the tax, and the municipal refund (a negative amount) (A). No B
        lines: Social Security is the state pool.

    Raises
    ------
    KeyError
        The table or the place lacks a field the law needs.
    """
    src = year["sources"]
    social_security = gross * year["social_security_rate"]
    deduction = specific_deduction(gross, social_security, year)
    taxable = max(0.0, gross - deduction - existence_abatement(gross, deduction, year))
    before_deductions = irs_scale(taxable, year["irs_table"]) + bands(taxable, year["solidarity_surcharge"])
    tax = max(0.0, before_deductions - sum(year["deductions"].values()))
    refund = max(0.0, year["municipal_share"] - place["keeps"]) * tax
    return [
        Line("A", "Social Security, employee share (11%)", social_security, src["social_security"]),
        Line("A", "IRS (with the solidarity surcharge, after the renter and family-expenses deductions)", tax,
             src["irs_table"]),
        Line("A", f"Municipal IRS refund ({place['municipality']} keeps {place['keeps']:.2%} of the 5% share)",
             -refund, src["municipal_share"]),
    ]
