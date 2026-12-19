"""Switzerland: direct federal tax, cantonal and communal income tax (Basel-Stadt, Bern, Geneva, Vaud, Zurich), the
employee's AHV/IV/EO and ALV contributions, and the employee's BVG (second pillar) legal minimum. Numbers:
``data/law/ch.json``.

Tax is the simple tax of the tariff times the multipliers (cantonal, communal), on the taxable income: pay minus the
employee's contributions minus the standard deductions. Pay (the net salary) is gross pay minus AHV/IV/EO, ALV, the
non-occupational accident premium (NBU) and the BVG contribution; the last two are the ESTV Steuerrechner's standard
estimates for an employee (the law deducts what is actually paid). The federal tax and the cantons round the taxable
income down to the full 100 francs (Geneva does not); every amount is rounded to whole francs as the calculator does
(``B`` is not rounded).

Rules that bite only at some pay levels, all modelled:

- Minor employment: pay of CHF 2,500 a year or less from one employer carries AHV/IV/EO and ALV only on request; the
  module takes "not requested", so both are zero up to that pay.
- ALV stops at the insured-pay ceiling (CHF 148,200); there is no ALV above it (the solidarity rate ended in 2023). AHV/IV/EO
  has no ceiling.
- BVG: nothing below the CHF 22,680 entry threshold; above it the coordinated salary is pay minus CHF 26,460, at least
  CHF 3,780, at most CHF 64,260 (the legal minimum, ``B``). The tax estimate has the floor but not the cap.
- Federal tariff: marginal steps to CHF 793,900, then a flat 11.5% of the whole taxable income from CHF 794,000; a
  federal tax under CHF 25 is not collected (so none below a taxable income of CHF 18,500).
- Insurance-premium deductions are higher without a pillar-2 contribution (pay at or below the entry threshold).
- Bern: deduction for modest income (CHF 1,100, less CHF 150 per full CHF 2,000 of taxable income over CHF 16,700).
- Vaud: deduction for modest taxpayers (CHF 17,000, less CHF 100 per started CHF 200 of net income over CHF 17,099); a
  tenant's rent deduction (rent at 25% of net pay, at most CHF 11,100, minus 20% of net income, at most CHF 6,800);
  cantonal and communal income tax together at most 30% of the taxable income; the cantonal base tax is cut by 5%.
- Geneva: the 12% rebate on the cantonal tax with its 47.5 centimes (the 1 home-care centime is not rebated); communal
  centimes apply to the base tax before the rebate.
- Basel-Stadt: the city levies no communal tax; the canton's tax is 100% of the simple tax.

Not modelled (a single employee with the standard deductions): church tax, pillar 3a, commuting, meals, child and
household deductions, any other optional deduction, the pay-on-request choice for minor employment, tax on wealth.
Health: the KVG premium is a flat bill, so ``health`` is not a layer.
"""

from __future__ import annotations

import math
from typing import Any

from .core import Line, bands

LAYERS = ("A", "B")


def _round(x: float) -> float:
    """Round to whole francs, halves up (the calculator's convention).

    Parameters
    ----------
    x:
        An amount in CHF.

    Returns
    -------
    float
        The amount rounded to a whole franc.

    Raises
    ------
    This function does not raise.
    """
    return float(math.floor(x + 0.5))


def _clamped_share(spec: dict[str, Any], net: float) -> float:
    """A flat-rate deduction: a share of net pay between a floor and a cap, or a flat sum, never above net pay.

    Parameters
    ----------
    spec:
        ``{"rate", "min", "max"}`` (share of net pay, rounded down to the franc, between min and max) or ``{"flat"}``.
    net:
        Net pay in CHF.

    Returns
    -------
    float
        The deduction.

    Raises
    ------
    KeyError
        The spec has neither ``flat`` nor ``rate``/``min``/``max``.
    """
    if "flat" in spec:
        return min(float(spec["flat"]), net)
    share = math.floor(float(spec["rate"]) * net)
    return min(net, min(max(share, float(spec["min"])), float(spec["max"])))


def _social(gross: float, soc: dict[str, Any]) -> dict[str, float]:
    """The employee's social contributions and the standard estimates the tax deductions use.

    Parameters
    ----------
    gross:
        Yearly gross pay in CHF.
    soc:
        The year's ``social`` table.

    Returns
    -------
    dict[str, float]
        ``ahv`` and ``alv`` (the contributions), ``nbu`` and ``bvg`` (estimates, deducted for tax only) and ``net`` (pay
        after the four, in whole francs).

    Raises
    ------
    KeyError
        The table lacks a field.
    """
    minor = gross <= float(soc["minor_wage_limit"])
    ahv = 0.0 if minor else _round(gross * float(soc["ahv_iv_eo_rate"]))
    alv = 0.0 if minor else _round(min(gross, float(soc["alv_ceiling"])) * float(soc["alv_rate"]))
    nbu = _round(min(gross, float(soc["nbu_ceiling"])) * float(soc["nbu_rate_assumed"]))
    bvg = soc["bvg"]
    coordinated = max(float(bvg["min_coordinated"]), gross - float(bvg["coordination_deduction"]))
    bvg_estimate = _round(coordinated * float(bvg["tax_estimate_rate"])) if gross > float(bvg["entry_threshold"]) else 0.0
    return {"ahv": ahv, "alv": alv, "nbu": nbu, "bvg": bvg_estimate, "net": _round(gross - ahv - alv - nbu - bvg_estimate)}


def _insurance(spec: dict[str, Any], pillar2: bool, premium: float) -> float:
    """The insurance-premium (and savings-interest) deduction of a tax.

    Parameters
    ----------
    spec:
        The tax's ``insurance`` table: ``with_pillar2``/``without_pillar2`` (a fixed maximum), or ``cap`` or
        ``premium_deduction_cap`` (the actual premium up to a cap).
    pillar2:
        Whether the person pays into the second pillar (the higher maximum applies without).
    premium:
        The assumed yearly health premium.

    Returns
    -------
    float
        The deduction in CHF.

    Raises
    ------
    KeyError
        The spec has none of the known forms.
    """
    if "with_pillar2" in spec:
        return float(spec["with_pillar2" if pillar2 else "without_pillar2"])
    return min(premium, float(spec.get("cap", spec.get("premium_deduction_cap"))))


def _federal_tax(taxable: float, fed: dict[str, Any]) -> float:
    """The direct federal tax on a taxable income (Art. 36 para. 1 DBG, tariff for people living alone).

    The statute gives, for each step of the tariff, the tax at its lower limit and the tax per further CHF 100 of
    income (the amounts at the limits are the statute's own, rounded to 5 Rappen); from CHF 794,000 the tax is a flat
    11.5% of the whole income. A tax under CHF 25 is not collected (Art. 36 para. 3 DBG).

    Parameters
    ----------
    taxable:
        Federal taxable income in CHF (rounded down to the full CHF 100 here).
    fed:
        The year's ``federal`` table: ``round_to``, ``minimum_collected`` and ``scale`` (``[lower limit, tax at the
        limit, tax per further CHF 100]`` in rising order).

    Returns
    -------
    float
        The tax before rounding to a whole franc; zero when under the collection minimum.

    Raises
    ------
    KeyError
        The table lacks a field.
    """
    amount = math.floor(taxable / fed["round_to"]) * fed["round_to"]
    lower, base, per_100 = [row for row in fed["scale"] if row[0] <= amount][-1]
    tax = float(base) + (amount - lower) / 100 * float(per_100)
    return tax if tax >= float(fed["minimum_collected"]) else 0.0


def _cantonal_taxable(code: str, c: dict[str, Any], net: float, pillar2: bool, premium: float) -> float:
    """The cantonal taxable income of the single employee.

    Parameters
    ----------
    code:
        The canton code (``BS``, ``BE``, ``GE``, ``VD``, ``ZH``).
    c:
        The canton's table.
    net:
        Net pay in CHF (gross minus AHV/IV/EO, ALV, NBU and the BVG estimate).
    pillar2:
        Whether the person pays into the second pillar.
    premium:
        The assumed yearly health premium.

    Returns
    -------
    float
        Taxable income in CHF, never below zero (not yet rounded down to 100).

    Raises
    ------
    KeyError
        The canton's table lacks a field.
    """
    income = net - _clamped_share(c["professional"], net) - _insurance(c["insurance"], pillar2, premium)
    income -= sum(float(d) for d in c.get("fixed_deductions", []))
    income = max(0.0, income)
    if code == "BE":
        m = c["moderate_income"]
        over = max(0.0, income - float(m["limit"]))
        income -= max(0.0, float(m["deduction"]) - float(m["reduction_per_step"]) * math.floor(over / float(m["step"])))
    elif code == "VD":
        m, r = c["modest_income"], c["rent"]
        over = max(0.0, income - float(m["limit"]))
        modest = max(0.0, float(m["deduction"]) - float(m["reduction_per_step"]) * math.ceil(over / float(m["step"])))
        rent = min(float(r["assumed_max"]), _round(float(r["assumed_share_of_net_pay"]) * net / 10) * 10)
        rent_deduction = _round(max(0.0, min(float(r["max_deduction"]), rent - float(r["excess_threshold"]) * income)))
        income -= modest + rent_deduction
    return max(0.0, income)


def _canton_lines(code: str, c: dict[str, Any], taxable: float, place: dict[str, Any], src: dict[str, str]) -> list[Line]:
    """The cantonal and communal income-tax lines on a cantonal taxable income.

    Parameters
    ----------
    code:
        The canton code.
    c:
        The canton's table.
    taxable:
        Cantonal taxable income in CHF.
    place:
        The place's parameters (``commune``, ``commune_multiplier``).
    src:
        The year's ``sources`` table.

    Returns
    -------
    list[Line]
        The cantonal line, the communal line (when the commune levies one) and the cantonal personal tax (when the
        canton has one), all layer A.

    Raises
    ------
    KeyError
        A table lacks a field.
    """
    step = c["round_to"]
    amount = math.floor(taxable / step) * step if step else taxable
    simple = bands(amount, c["bands"])
    commune_mult = float(place["commune_multiplier"])
    if code == "GE":
        canton_mult = (1 - float(c["canton_rebate"])) * float(c["canton_centimes"]) + float(c["home_care_centime"])
    elif code == "VD":
        canton_mult = float(c["coefficient"]) * (1 - float(c["base_reduction"]))
    else:
        canton_mult = float(c["canton_multiplier"])
    canton_tax = simple * canton_mult
    commune_tax = simple * commune_mult
    canton_amount, commune_amount = _round(canton_tax), _round(commune_tax)
    if code == "VD":
        cap = float(c["max_total_rate"]) * taxable
        if canton_tax + commune_tax > cap:
            canton_amount = _round(cap * canton_tax / (canton_tax + commune_tax))
            commune_amount = math.floor(cap) - canton_amount
    lines = [Line("A", f"Cantonal income tax ({c['name']})", canton_amount, src[code])]
    if commune_mult > 0:
        lines.append(Line("A", f"Communal income tax ({place['commune']})", commune_amount, src[code]))
    if c.get("personal_tax"):
        lines.append(Line("A", f"Cantonal personal tax ({c['name']})", float(c["personal_tax"]), src[code]))
    return lines


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Swiss employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in CHF.
    year:
        The year's table from ``data/law/ch.json``.
    place:
        The place's parameters: ``canton`` (``BS``, ``BE``, ``GE``, ``VD`` or ``ZH``), ``commune`` and
        ``commune_multiplier`` (a fraction of the simple tax).

    Returns
    -------
    list[Line]
        Federal, cantonal and communal income tax, the personal tax where there is one, AHV/IV/EO and ALV (A); the BVG
        employee minimum (B). Nothing for pay of zero or less.

    Raises
    ------
    KeyError
        The year's table or the place lacks a field.
    """
    if gross <= 0:
        return []
    src = year["sources"]
    soc = year["social"]
    s = _social(gross, soc)
    pillar2 = s["bvg"] > 0
    premium = float(soc["health_premium_assumed"])
    fed = year["federal"]
    fed_taxable = max(0.0, s["net"] - _clamped_share(fed["professional"], s["net"]) - _insurance(fed["insurance"], pillar2, premium))
    code = place["canton"]
    canton = year["cantons"][code]
    taxable = _cantonal_taxable(code, canton, s["net"], pillar2, premium)
    bvg = soc["bvg"]
    coordinated = min(float(bvg["max_coordinated"]), max(float(bvg["min_coordinated"]), gross - float(bvg["coordination_deduction"])))
    minimum = float(bvg["employee_rate"]) * coordinated if gross > float(bvg["entry_threshold"]) else 0.0
    return [
        Line("A", "Direct federal income tax", _round(_federal_tax(fed_taxable, fed)), src["federal_tariff"]),
        *_canton_lines(code, canton, taxable, place, src),
        Line("A", "AHV/IV/EO employee contributions", s["ahv"], src["ahv_iv_eo"]),
        Line("A", "ALV unemployment insurance, employee contribution", s["alv"], src["alv"]),
        Line("B", "BVG pension, employee half of the legal minimum", minimum, src["bvg"]),
    ]
