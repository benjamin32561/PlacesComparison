"""Austria: wage tax (Lohnsteuer) on 14 salaries, the employee's social insurance, and its health share. Numbers:
``data/law/at.json``.

The pay is 14 equal salaries: 12 regular pays and two special pays (the 13th and 14th). Social insurance is charged on the
regular pays up to the monthly ceiling and on the special pays up to the special-pay ceiling; the Arbeiterkammer levy and
the housing levy are charged on the regular pays only. The unemployment share steps down for a low monthly pay (AMPFG
§2a); below the Geringfügigkeitsgrenze there is no employee social insurance. The regular pays' taxable income is the pay
less its social insurance and the working-expense allowance, taxed at the progressive tariff; the transport credit, with
its low-income surcharge, comes off the tax. If that makes the tax negative, 55% of the social insurance paid, up to a
maximum, is refunded (SV-Rückerstattung; the surcharge's income test also raises the maximum). The special pays, after
their social insurance, are taxed at fixed rates (the first EUR 620 free) up to the limit; above it, or when a sixth of
the regular annual pay is no more than the threshold, they are taxed with the regular pay. The fixed-rate tax on the special pays is added after the refund test (it is not netted
against a negative tax on the regular pays; the statute does not say, so this is an assumption). ``health`` is the 3.87% health
share, never part of ``A``; B is zero (the employer pays the Abfertigung-neu contribution).

Not modelled: the special pays' unemployment step is taken from the regular monthly pay (the statute names only the monthly
base), the Pendlerpauschale and Pendlereuro (no commuter), child and single-earner credits (no children), church
contribution, the Schlechtwetter and Nachtschwerarbeit levies (not for a salaried employee), a pay that is not 14 equal
salaries, the Freibetragsbescheid.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B", "health")


def unemployment_rate(monthly: float, si: dict[str, Any]) -> float:
    """The employee's unemployment-insurance rate for a monthly pay.

    Parameters
    ----------
    monthly:
        The regular monthly pay in EUR.
    si:
        The year's ``social_insurance`` table.

    Returns
    -------
    float
        0%, 1% or 2% in the low-income steps (the step applies to the whole base), else the full rate.

    Raises
    ------
    KeyError
        The table lacks a rate field.
    """
    for upper, rate in si["unemployment_low_income_steps"]:
        if monthly <= upper:
            return float(rate)
    return float(si["unemployment_rate"])


def transport_credit(taxable: float, year: dict[str, Any]) -> tuple[float, float]:
    """The transport credit and its low-income surcharge.

    Parameters
    ----------
    taxable:
        The regular pays' taxable income in EUR, the income the surcharge's test uses.
    year:
        The year's table.

    Returns
    -------
    tuple[float, float]
        The credit, and the surcharge: full up to the first income limit, then falling evenly to zero at the second.

    Raises
    ------
    KeyError
        The table lacks a credit field.
    """
    s = year["transport_credit_surcharge"]
    if taxable <= s["full_until"]:
        share = 1.0
    elif taxable >= s["zero_from"]:
        share = 0.0
    else:
        share = (s["zero_from"] - taxable) / (s["zero_from"] - s["full_until"])
    return float(year["transport_credit"]), s["amount"] * share


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from an Austrian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR, paid as 14 equal salaries.
    year:
        The year's table from ``data/law/at.json``.
    place:
        The place's parameters: ``housing_levy_rate`` is the employee's housing-levy rate in the employer's province.

    Returns
    -------
    list[Line]
        Wage tax, pension, unemployment, Arbeiterkammer levy, housing levy and the SV-Rückerstattung (A); the health
        share (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    si = year["social_insurance"]
    sp = year["special_pays"]
    monthly = gross / (sp["regular_pays"] + sp["count"])
    regular = monthly * sp["regular_pays"]
    special = monthly * sp["count"]
    housing = place.get("housing_levy_rate", si["default_housing_levy_rate"])

    liable = monthly > si["marginal_limit_monthly"]
    base_regular = min(monthly, si["monthly_ceiling"]) * sp["regular_pays"] if liable else 0.0
    base_special = min(special, si["special_pay_ceiling"]) if liable else 0.0
    av = unemployment_rate(monthly, si)
    health = si["health_rate"] * (base_regular + base_special)
    pension = si["pension_rate"] * (base_regular + base_special)
    unemployment = av * (base_regular + base_special)
    chamber = si["chamber_rate"] * base_regular
    housing_levy = housing * base_regular
    sv_regular = (si["health_rate"] + si["pension_rate"] + av) * base_regular + (chamber + housing_levy)
    sv_special = (si["health_rate"] + si["pension_rate"] + av) * base_special

    taxable = max(0.0, regular - sv_regular - year["working_expense_allowance"])
    special_net = max(0.0, special - sv_special)
    if regular / sp["regular_pays"] * sp["count"] <= sp["sixth_exemption_threshold"]:
        fixed, extra = 0.0, special_net
    else:
        fixed = min(special_net, sp["fixed_rate_limit"])
        extra = special_net - fixed
    taxable += extra
    special_tax = bands(fixed, sp["fixed_rate_bands"])
    credit, surcharge = transport_credit(taxable, year)
    tax = bands(taxable, year["bands"]) - credit - surcharge

    refund = 0.0
    if tax < 0:
        r = year["sv_refund"]
        cap = r["maximum"] + (r["bonus"] if surcharge > 0 else 0.0)
        refund = min(-tax, r["rate"] * (sv_regular + sv_special), cap)
        tax = 0.0
    tax += special_tax
    return [
        Line("A", "Wage tax (Lohnsteuer), regular pays and 13th/14th", tax, src["income_tax"]),
        Line("A", "Pension insurance, employee share", pension, src["social_insurance"]),
        Line("A", "Unemployment insurance, employee share", unemployment, src["social_insurance"]),
        Line("A", "Arbeiterkammer levy", chamber, src["social_insurance"]),
        Line("A", "Housing levy (Wohnbauförderungsbeitrag)", housing_levy, src["social_insurance"]),
        Line("A", "SV-Rückerstattung (refund of social insurance when the wage tax is negative)", -refund if refund else 0.0, src["tariff_and_credits"]),
        Line("health", "Health insurance, employee share", health, src["social_insurance"]),
    ]
