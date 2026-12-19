"""Denmark: AM-bidrag, municipal tax, bundskat, mellemskat, topskat and toptopskat, and the employee's ATP share.
Numbers: ``data/law/dk.json``.

The employee's third of the ATP contribution is deducted before anything else: it is not taxable income and carries no
AM-bidrag. AM-bidrag (8%) on the rest gives the personal income. The employment and job deductions (on the AM-liable
pay) reduce the taxable income that municipal tax is charged on; the personal allowance is deducted from both the
municipal base and the bundskat base. Mellemskat, topskat and toptopskat are charged on personal income above their
limits. The 44.57% tax ceiling covers municipal tax, bundskat and mellemskat; it is applied by cutting the mellemskat
rate. The person is not a member of the Folkekirke, so there is no church tax. Health care is tax-funded, so ``health``
is not a layer.

Not encoded (the law has them, the single earner does not use them): church tax, the ATP tiers for part-time work (the
person is full-time, 117 hours or more a month, so the employee share is DKK 99 a month and is capped at the pay), the
green check and other transfers, the commuting, union-fee and interest deductions, and the extra employment deduction
for single parents.
"""

from __future__ import annotations

from typing import Any

from .core import Line, between

LAYERS = ("A", "B")


def deductions(am_base: float, year: dict[str, Any]) -> float:
    """The employment deduction plus the job deduction.

    Parameters
    ----------
    am_base:
        The AM-liable pay (gross less the employee's ATP share) in DKK.
    year:
        The year's table.

    Returns
    -------
    float
        ``min(rate × pay, max)`` for the employment deduction, plus ``min(rate × (pay − from), max)`` for the job
        deduction, which is zero at or below its starting income.

    Raises
    ------
    KeyError
        The table lacks ``employment_deduction`` or ``job_deduction``.
    """
    emp = year["employment_deduction"]
    job = year["job_deduction"]
    employment = min(float(emp["rate"]) * am_base, float(emp["max"]))
    jobfradrag = min(float(job["rate"]) * max(0.0, am_base - float(job["from"])), float(job["max"]))
    return employment + jobfradrag


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Danish employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in DKK.
    year:
        The year's table from ``data/law/dk.json``.
    place:
        The place's parameters: ``municipal_rate``, the municipality's income-tax rate as a fraction.

    Returns
    -------
    list[Line]
        AM-bidrag, municipal tax, bundskat, mellemskat, topskat and toptopskat (A); the ATP employee share (B).

    Raises
    ------
    KeyError
        The year's table or the place lacks a field the law needs.
    """
    src = year["sources"]
    atp = min(float(year["atp_employee_monthly"]) * 12, gross)
    am_base = gross - atp
    am = am_base * float(year["am_rate"])
    personal = am_base - am
    allowance = float(year["personal_allowance"])
    taxable = personal - deductions(am_base, year)
    municipal = float(place["municipal_rate"])
    bund = float(year["bund_rate"])
    mellem, top, toptop = year["mellem"], year["top"], year["toptop"]
    mellem_rate = min(float(mellem["rate"]), max(0.0, float(year["tax_ceiling"]) - municipal - bund))
    return [
        Line("A", "Arbejdsmarkedsbidrag (AM-bidrag)", am, src["state_tax"]),
        Line("A", "Kommuneskat (municipal income tax)", between(taxable, municipal, allowance), src["municipal"]),
        Line("A", "Bundskat", between(personal, bund, allowance), src["state_tax"]),
        Line("A", "Mellemskat", between(personal, mellem_rate, float(mellem["from"])), src["state_tax"]),
        Line("A", "Topskat", between(personal, float(top["rate"]), float(top["from"])), src["state_tax"]),
        Line("A", "Toptopskat", between(personal, float(toptop["rate"]), float(toptop["from"])), src["state_tax"]),
        Line("B", "ATP, employee share (ATP Livslang Pension)", atp, src["atp"]),
    ]
