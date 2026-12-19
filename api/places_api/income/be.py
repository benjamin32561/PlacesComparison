"""Belgium: employee social security (ONSS) with the social work bonus, the special social security contribution,
federal personal income tax with the regional surcharge, and the municipal surcharge. Numbers: ``data/law/be.json``.

Taxable income is gross pay less the employee's ONSS contributions and the flat professional-expense allowance (30%,
capped). The federal scale applies to it, less the tax on the tax-free amount (never below zero). The federal tax is
multiplied by one minus the regional autonomy factor, the region adds its surcharge on that reduced tax, and the
commune adds its percentage on federal plus regional tax. ONSS is 13.07% of all pay, no ceiling, less the social work
bonus (two components that fall away as the monthly pay rises; it cannot exceed the contributions). The special social
security contribution is a fixed schedule on quarterly pay (single taxpayer). The health-care insurance share of ONSS
(3.55%) is the ``health`` layer; the work bonus is taken off the other ONSS shares first.

Not modelled (low pay and family): the fiscal work bonus (a withholding-tax reduction), reductions for replacement
income, tax credits and the extra tax-free amounts for children, disability or other dependants (the person has none),
and the 13th-month and holiday-pay timing (pay is taken as even over 12 months). The work bonus uses the table in force
from 1 September 2026 for the whole year.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B", "health")  # B has no lines: no statute makes the employee pay into a supplementary pension


def special_contribution(gross: float, year: dict[str, Any]) -> float:
    """The special social security contribution for a single taxpayer.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR, taken as even over four quarters.
    year:
        The year's table.

    Returns
    -------
    float
        Four times the quarterly amount: nothing below the first threshold, then each step's base plus its rate on the
        pay above the step's start, up to the flat top amount.

    Raises
    ------
    KeyError
        The table lacks ``special_contribution_quarterly``.
    """
    quarter = gross / 4.0
    amount = 0.0
    for step in year["special_contribution_quarterly"]:
        if quarter >= float(step["from"]):
            amount = float(step["base"]) + float(step["rate"]) * (quarter - float(step["from"]))
    return 4.0 * amount


def work_bonus(gross: float, year: dict[str, Any]) -> float:
    """The yearly social work bonus (reduction of the employee's ONSS) at an even monthly pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The sum of the low-wage and very-low-wage components over the months: each is its base amount up to its
        threshold, falling linearly to zero at its end, rounded to the cent each month.

    Raises
    ------
    KeyError
        The table lacks ``work_bonus``.
    """
    wb = year["work_bonus"]
    months = float(wb["months"])
    monthly = gross / months
    total = 0.0
    for part in (wb["volet_a"], wb["volet_b"]):
        if monthly <= float(part["full_until"]):
            amount = float(part["base"])
        elif monthly < float(part["end"]):
            amount = max(0.0, float(part["base"]) - float(part["slope"]) * (monthly - float(part["full_until"])))
        else:
            amount = 0.0
        total += round(amount, 2)
    return months * total


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Belgian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/be.json``.
    place:
        The place's parameters: ``region`` (``flanders``, ``wallonia`` or ``brussels``) and ``municipal_rate`` (the
        commune's percentage as a fraction of the state income tax).

    Returns
    -------
    list[Line]
        ONSS (without its health-care share), income tax, regional and municipal surcharges, and the special social
        security contribution (A); the ONSS health-care share (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs, or the place has no region.
    """
    src = year["sources"]
    onss = year["onss"]
    health_rate = float(onss["health_care"])
    other_rate = float(onss["pensions"]) + float(onss["sickness_benefit"]) + float(onss["unemployment"])
    bonus = min(work_bonus(gross, year), gross * (health_rate + other_rate))
    other_onss = max(0.0, gross * other_rate - bonus)
    health = gross * health_rate - max(0.0, bonus - gross * other_rate)
    contributions = other_onss + health
    exp = year["expenses"]
    taxable = max(0.0, gross - contributions - min(gross * float(exp["rate"]), float(exp["maximum"])))
    state = max(0.0, bands(taxable, year["federal_bands"])
                - min(float(year["tax_free_amount"]), taxable) * float(year["tax_free_rate"]))
    federal = state * (1.0 - float(year["autonomy_factor"]))
    regional = federal * float(year["regional_rates"][place["region"]])
    municipal = (federal + regional) * float(place["municipal_rate"])
    return [
        Line("A", "Employee social security (ONSS), without the health-care share", other_onss, src["onss"]),
        Line("A", "Federal personal income tax (after the autonomy factor)", federal, src["income_tax"]),
        Line("A", f"Regional income-tax surcharge ({place['region']})", regional, src["regional_surcharge"]),
        Line("A", "Municipal surcharge on income tax", municipal, src["municipal_tax"]),
        Line("A", "Special social security contribution", special_contribution(gross, year), src["special_contribution"]),
        Line("health", "ONSS health-care insurance contribution (assurance maladie-invalidité, soins de santé)",
             health, src["onss"]),
    ]
