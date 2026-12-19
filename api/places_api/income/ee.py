"""Estonia: income tax, the employee's unemployment insurance premium, and the employee's II-pillar funded pension
contribution. Numbers: ``data/law/ee.json``.

The employee's unemployment insurance premium and the II-pillar contribution are both taken out of pay before income
tax, as is the basic exemption (which from 2026 is a flat amount and no longer falls as income rises); the tax rate is
then applied to what is left, never below zero. There is no municipal income tax. The 33% social tax that funds
health care is paid by the employer on top of gross pay, so the employee pays no health contribution and ``health`` is
not a layer here. The unemployment premium goes to ``A`` with the income tax; the II-pillar contribution (the default
rate, into the person's own pension account) is ``B``.

Across all pay levels: the basic exemption can never push the taxable amount below zero (at low pay income tax is zero
and the two premiums are still paid), and neither the unemployment premium nor the II-pillar contribution has a ceiling in
the pages read, so every figure rises with pay without a cap. Not modelled, because they do not apply to the single
27-year-old resident employee: the pensionable-age basic exemption (EUR 776 a month) and the end of the unemployment
premium at pensionable age, the higher II-pillar rates (4% or 6% on application) and leaving the II pillar, and the
non-resident rules (no basic exemption at higher pay, no II pillar). The calculation is on the year as twelve equal
monthly pays, the way the employer withholds it.
"""

from __future__ import annotations

from typing import Any

from .core import Line

LAYERS = ("A", "B")


def taxable_income(gross: float, year: dict[str, Any]) -> float:
    """Pay that income tax is charged on.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        Gross pay minus the unemployment premium, the funded-pension contribution and the basic exemption, never below
        zero.

    Raises
    ------
    KeyError
        The table lacks a field the law needs.
    """
    return max(0.0, gross * (1 - year["unemployment_insurance_rate"] - year["funded_pension_rate"])
               - year["basic_exemption"])


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from an Estonian resident employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/ee.json``.
    place:
        The place's parameters; Estonia has no municipal income tax, so none are used.

    Returns
    -------
    list[Line]
        Income tax and the unemployment insurance premium (A), the II-pillar funded pension contribution (B).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    return [
        Line("A", "Income tax", taxable_income(gross, year) * year["income_tax_rate"], src["income_tax"]),
        Line("A", "Unemployment insurance premium, employee", gross * year["unemployment_insurance_rate"],
             src["unemployment_insurance"]),
        Line("B", "II-pillar funded pension contribution", gross * year["funded_pension_rate"], src["funded_pension"]),
    ]
