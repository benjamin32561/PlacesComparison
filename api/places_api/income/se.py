"""Sweden: state and municipal income tax, burial fee, public-service fee, the general pension fee with its credit, the
job tax credit and the earned-income credit. Numbers: ``data/law/se.json``.

Order of the law (Skatteverket, SKV 433): fastställd förvärvsinkomst (gross pay, rounded down to whole hundreds) less the
grundavdrag is the taxable income. Municipal + regional tax and the burial fee are charged on it, state tax on the part
above the bracket limit, the public-service fee at 1% up to a cap. The general pension fee is 7% of pay up to a ceiling
and is returned in full as a tax credit (limited to state + municipal tax). The job tax credit and the earned-income
credit are set against the municipal tax left after the pension-fee credit (which is taken off municipal tax first). The person is under 66, not a seaman, with no church membership.

Not encoded (the law has them, the single earner does not use them): the higher grundavdrag and lower credits from
age 66, the sea-income table, church fee, the credit for sickness and activity compensation, and the SEK 200 minimum for
state tax. Under 18 the public-service fee is not charged (the person is 27). Health care is tax-funded, so ``health`` is
not a layer.
"""

from __future__ import annotations

import math
from typing import Any

from .core import Line

LAYERS = ("A", "B")


def whole(amount: float, on: bool) -> float:
    """Drop the öre, as the withholding tables do.

    Parameters
    ----------
    amount:
        An amount in SEK.
    on:
        Whether to round down to whole kronor.

    Returns
    -------
    float
        ``floor(amount)`` when ``on``, else the amount unchanged.

    Raises
    ------
    This function does not raise.
    """
    return float(math.floor(amount + 1e-9)) if on else amount


def basic_allowance(ffi: float, year: dict[str, Any]) -> float:
    """The basic allowance (grundavdrag) for a person under 66.

    Parameters
    ----------
    ffi:
        Fastställd förvärvsinkomst in SEK.
    year:
        The year's table.

    Returns
    -------
    float
        The allowance from the price-base table (flat, rising at 20%, flat, falling at 10%, then the minimum), rounded up
        to whole hundreds and never above the income.

    Raises
    ------
    KeyError
        The table lacks ``price_base_amount`` or ``grundavdrag``.
    """
    pbb = float(year["price_base_amount"])
    g = year["grundavdrag"]
    if ffi <= g["rise_from"] * pbb:
        raw = g["floor"] * pbb
    elif ffi <= g["flat_from"] * pbb:
        raw = g["floor"] * pbb + g["rise_rate"] * (ffi - g["rise_from"] * pbb)
    elif ffi <= g["fall_from"] * pbb:
        raw = g["flat"] * pbb
    elif ffi <= g["min_from"] * pbb:
        raw = g["flat"] * pbb - g["fall_rate"] * (ffi - g["fall_from"] * pbb)
    else:
        raw = g["min"] * pbb
    return min(ffi, math.ceil(raw / 100 - 1e-9) * 100.0)


def job_credit(ffi: float, allowance: float, rate: float, year: dict[str, Any]) -> float:
    """The job tax credit (skattereduktion för arbetsinkomst) before it is limited by municipal tax.

    Parameters
    ----------
    ffi:
        Work income (fastställd förvärvsinkomst) in SEK.
    allowance:
        The grundavdrag in SEK.
    rate:
        Municipal + regional tax rate as a fraction (without burial or church fee).
    year:
        The year's table.

    Returns
    -------
    float
        ``(income part − allowance) × rate`` rounded down to whole kronor, never below zero, where the income part rises
        in four steps from the price base amount.

    Raises
    ------
    KeyError
        The table lacks ``job_credit`` or ``price_base_amount``.
    """
    pbb = float(year["price_base_amount"])
    for row in year["job_credit"]:
        if row["upto_pbb"] is None or ffi <= row["upto_pbb"] * pbb:
            part = row["base_pbb"] * pbb + row["rate"] * (ffi - row["from_pbb"] * pbb)
            return max(0.0, float(math.floor((part - allowance) * rate + 1e-9)))
    return 0.0


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Swedish employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in SEK.
    year:
        The year's table from ``data/law/se.json``.
    place:
        The place's parameters: ``municipal_rate``, ``regional_rate``, ``burial_rate`` (fractions), and optionally
        ``whole_kronor`` to drop the öre at each step like the withholding tables.

    Returns
    -------
    list[Line]
        Municipal and regional tax, state tax, burial fee, public-service fee, the general pension fee and its credit,
        the job tax credit and the earned-income credit (A); no B.

    Raises
    ------
    KeyError
        The year's table or the place lacks a field the law needs.
    """
    doc = year["sources"]["technical_description"]
    cut = bool(place.get("whole_kronor", False))
    ibb = float(year["income_base_amount"])
    pbb = float(year["price_base_amount"])
    ffi = math.floor(gross / 100) * 100.0
    allowance = basic_allowance(ffi, year)
    taxable = max(0.0, ffi - allowance)
    rate = float(place["municipal_rate"]) + float(place["regional_rate"])
    municipal = whole(taxable * rate, cut)
    state = whole(float(year["state_tax"]["rate"]) * max(0.0, taxable - float(year["state_tax"]["from"])), cut)
    burial = whole(taxable * float(place["burial_rate"]), cut)
    ps = year["public_service"]
    public_service = whole(min(taxable, float(ps["ceiling_ibb"]) * ibb) * float(ps["rate"]), True)
    pf = year["pension_fee"]
    fee = 0.0
    if ffi >= float(pf["min_pbb"]) * pbb:
        fee = math.ceil(float(pf["rate"]) * min(ffi, float(pf["ceiling_ibb"]) * ibb) / 100 - 0.5) * 100.0
    fee_credit = min(fee, municipal + state)
    left = max(0.0, municipal - fee_credit)  # the pension-fee credit is set against municipal tax first
    job = min(job_credit(ffi, allowance, rate, year), left)
    ei = year["earned_income_credit"]
    earned = 0.0
    if taxable > float(ei["from"]):
        earned = min(float(ei["max"]), float(math.floor((taxable - float(ei["from"])) * float(ei["rate"]) + 1e-9)))
    earned = min(earned, left - job)
    return [
        Line("A", "Kommunal inkomstskatt (municipal and regional income tax)", municipal, doc),
        Line("A", "Statlig inkomstskatt (state income tax)", state, doc),
        Line("A", "Begravningsavgift (burial fee)", burial, doc),
        Line("A", "Public service-avgift", public_service, doc),
        Line("A", "Allmän pensionsavgift (general pension fee)", fee, doc),
        Line("A", "Skattereduktion för allmän pensionsavgift", -fee_credit, doc),
        Line("A", "Skattereduktion för arbetsinkomst (job tax credit)", -job, doc),
        Line("A", "Skattereduktion för förvärvsinkomst (earned-income credit)", -earned, doc),
    ]
