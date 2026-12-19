"""Moldova: the employee's health insurance premium and the flat personal income tax. Numbers: ``data/law/md.json``.

The employee pays a mandatory health insurance premium of 9% of the salary with no ceiling (Law LP321/2025 art. 4(1)); it
is the ``health`` layer and is never part of ``A``. The state social insurance contribution (24%) is the employer's only,
so the employee has no pension or other social contribution and ``B`` has no lines. Income tax is a flat 12% on the salary
minus the health premium (Fiscal Code art. 15 a), 35^2(1)), after the personal exemption when the annual taxable income is
below the exemption limit (art. 33(1)); the exemption is a cliff: at or above the limit it is lost entirely. There is no
local income tax.

Not encoded: dependant and spouse exemptions, the higher personal exemption of the disabled and other protected groups,
the education, voluntary-insurance and first-home-loan deductions, the minimum contribution base (it is the employer's
social contribution that has one), the exemption being claimed at only one employer, and the special regimes (IT park,
day workers).
"""

from __future__ import annotations

from typing import Any

from .core import Line

LAYERS = ("A", "B", "health")


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Moldovan employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in MDL.
    year:
        The year's table from ``data/law/md.json``.
    place:
        The place's parameters (none: tax and premium are national).

    Returns
    -------
    list[Line]
        Income tax (A), the health insurance premium (health). No B line.

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    premium = gross * year["health_premium_rate"]
    income = gross - premium
    exemption = year["personal_exemption"] if income < year["exemption_income_limit"] else 0.0
    tax = max(0.0, income - exemption) * year["income_tax_rate"]
    return [
        Line("A", "Income tax (flat 12%)", tax, src["income_tax"]),
        Line("health", "Mandatory health insurance premium (employee 9%)", premium, src["health_premium"]),
    ]
