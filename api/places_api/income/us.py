"""United States: federal income tax, FICA, state income tax, local income taxes and employee payroll programs.
Numbers: ``data/law/us.json``.

The person is a single, 27-year-old employee with wages only (no other income, no children, standard deduction, no
pre-tax benefits). Layers:

- ``A``: federal income tax + Social Security (6.2% up to the wage base) + state income tax + city/county/school-district
  income or wage taxes + the state employee payroll programs (paid family/medical leave, disability, unemployment
  withholding, WA Cares). The Additional Medicare Tax is not in A.
- ``health``: the employee Medicare tax, 1.45% of all wages plus 0.9% above $200,000 (a payment the law sets as a share
  of pay). Private or employer health premiums are not income-based and stay data cells.
- ``B``: nothing. No US statute forces an employee payment into the employee's own named fund (a 401(k) and the state
  auto-IRA programs are optional or opt-out), so B has no lines and totals 0.

The module is table-driven. ``us.json`` holds one spec per state (``years[year]["states"]``) and one per local-tax type
(``years[year]["local_taxes"]``); a place names its state and its local taxes in ``places``. Most states run through
``_generic_tax`` (taxable income = income minus a deduction and an exemption, then bands); New York (recapture of the
lower brackets' benefit, household credit, NYC) and Connecticut (bracket phase-out add-back, benefit recapture, personal
credit) have their own functions. Wages are the whole of income, so adjusted gross income equals gross pay everywhere.

Scope, for any gross from $1,000 to $10,000,000: the standard deductions and exemptions of every state here are applied
with their phase-outs where the law read for this file has them (Maine's standard deduction, Rhode Island, Maryland, Ohio,
Illinois, Wisconsin, Connecticut, Oregon's federal-tax subtraction, Utah's credit, New York's recapture and household
credit, the Social Security wage base, Additional Medicare above $200,000, the payroll programs' wage caps).

Not encoded, so no one should trust the module for them: refundable credits and benefits (the federal and state EITC,
child credits, the Saver's credit); low-income state credits other than those named above (the California renter's credit,
the Massachusetts limited-income credit, Ohio's exemption credits, the Michigan, Arizona and Georgia low-income credits,
the NJ property-tax credit option, the NYC household credit); the New York school-tax credit is used up to the state plus
city tax and the rest is not refunded; California's exemption-credit phase-out above the high-income threshold; Maine's personal-exemption phase-out
above $341,000; Minnesota's standard-deduction limitation above $244,400; New York above $25,000,000 (the 10.9% tier);
state tax on the Social Security wage-base changes after 2026. Pennsylvania's local services tax is charged from $12,000
of pay as the statute states it (not re-read). Local taxes are those of the person's own city of residence, who also works
there.
"""

from __future__ import annotations

import math
from typing import Any

from .core import Line, bands, between

LAYERS = ("A", "B", "health")


def _step(table: list[list[float | None]], value: float) -> float:
    """The amount of a step table: the first row whose upper limit reaches the value.

    Parameters
    ----------
    table:
        ``[[upper, amount], ...]`` in rising order; the last upper limit is None (no limit).
    value:
        The quantity looked up (for example adjusted gross income).

    Returns
    -------
    float
        The amount of the first row with ``value <= upper``.

    Raises
    ------
    ValueError
        The table is empty.
    """
    if not table:
        raise ValueError("empty step table")
    for upper, amount in table:
        if upper is None or value <= float(upper):
            return float(amount)
    return float(table[-1][1])


def _table_tax(amount: float, rows: list[list[float]]) -> float:
    """Tax from a published schedule of ``base plus rate on the excess`` rows.

    Parameters
    ----------
    amount:
        The taxable amount.
    rows:
        ``[[lower, base, rate], ...]`` in rising order of ``lower``: the tax is ``base + rate * (amount - lower)`` for the
        last row whose ``lower`` the amount reaches. (Several states print rounded base amounts, so the schedule is used as
        printed rather than rebuilt from the rates.)

    Returns
    -------
    float
        The tax; zero for an amount of zero or less.

    Raises
    ------
    ValueError
        The rows are not in rising order.
    """
    if amount <= 0:
        return 0.0
    chosen = rows[0]
    for row in rows:
        if row[0] < chosen[0]:
            raise ValueError(f"rows not rising at {row[0]}")
        if amount >= row[0]:
            chosen = row
    lower, base, rate = chosen
    return base + rate * (amount - lower)


def _schedule_tax(taxable: float, spec: dict[str, Any]) -> float:
    """Tax on a taxable income from a spec's ``rows`` (published schedule) or ``brackets`` (marginal bands).

    Parameters
    ----------
    taxable:
        The taxable income.
    spec:
        A state or local spec holding ``rows`` or ``brackets``.

    Returns
    -------
    float
        The tax.

    Raises
    ------
    KeyError
        The spec holds neither.
    """
    return _table_tax(taxable, spec["rows"]) if "rows" in spec else bands(taxable, spec["brackets"])


def _federal_income_tax(gross: float, fed: dict[str, Any]) -> float:
    """Federal income tax on wages for a single filer taking the standard deduction.

    Parameters
    ----------
    gross:
        Yearly wages in USD.
    fed:
        The ``federal`` table of the year.

    Returns
    -------
    float
        Tax on ``gross`` minus the standard deduction, under the ordinary brackets.

    Raises
    ------
    KeyError
        The table lacks ``standard_deduction`` or ``brackets``.
    """
    return bands(max(0.0, gross - float(fed["standard_deduction"])), fed["brackets"])


def _federal_lines(gross: float, year: dict[str, Any]) -> list[Line]:
    """The federal lines: income tax and Social Security (A), Medicare (health).

    Parameters
    ----------
    gross:
        Yearly wages in USD.
    year:
        The year's table.

    Returns
    -------
    list[Line]
        Federal income tax, Social Security (A) and Medicare including the Additional Medicare Tax (health).

    Raises
    ------
    KeyError
        The year's table lacks a federal field.
    """
    fed, src = year["federal"], year["sources"]
    ss, med = fed["social_security"], fed["medicare"]
    return [
        Line("A", "Federal income tax", _federal_income_tax(gross, fed), src["federal_income_tax"]),
        Line("A", "Social Security tax (employee)", between(gross, ss["rate"], 0.0, ss["wage_base"]), src["social_security"]),
        Line("health", "Medicare tax (employee), including the Additional Medicare Tax",
             gross * med["rate"] + between(gross, med["additional_rate"], med["additional_threshold"]), src["medicare"]),
    ]


def _payroll_lines(gross: float, spec: dict[str, Any], year: dict[str, Any]) -> list[Line]:
    """A state's employee payroll programs (paid leave, disability, unemployment withholding).

    Parameters
    ----------
    gross:
        Yearly wages in USD.
    spec:
        The state's spec; its ``payroll`` list holds ``{label, rate, wage_base, share, source}`` items. ``wage_base`` is a
        dollar cap, ``"social_security"`` for the Social Security wage base, or null for no cap; ``share`` is the part of
        the rate the employee pays (default 1); ``weekly_cap`` is a dollar cap per week of the whole year's amount.
    year:
        The year's table.

    Returns
    -------
    list[Line]
        One A line per program.

    Raises
    ------
    KeyError
        A program lacks ``label``, ``rate`` or ``source``.
    """
    lines = []
    for item in spec.get("payroll", []):
        cap = item.get("wage_base")
        cap = year["federal"]["social_security"]["wage_base"] if cap == "social_security" else cap
        amount = between(gross, item["rate"] * item.get("share", 1.0), 0.0, cap)
        if "annual_cap" in item:
            amount = min(amount, float(item["annual_cap"]))
        lines.append(Line("A", item["label"], amount, item["source"]))
    return lines


def _standard_deduction(agi: float, spec: Any) -> float:
    """A state's standard deduction at an income, with its phase-out where it has one.

    Parameters
    ----------
    agi:
        Adjusted gross income (wages).
    spec:
        A number, or a dict with ``amount`` and one of: ``pct_of_agi`` (with ``min``, ``max``), ``sliding``
        (``{"to_income", "rate", "offset", "zero_at"}``: the amount until ``to_income``, then reduced by ``rate`` times the
        excess over ``offset``, zero from ``zero_at``), ``linear_phaseout`` (``{"start", "width"}``: reduced by the
        fraction of the excess over ``start`` to ``width``), or ``step_phaseout`` (``{"start", "step", "factors"}``).

    Returns
    -------
    float
        The deduction, never below zero.

    Raises
    ------
    KeyError
        A dict spec lacks a field its kind needs.
    """
    if not isinstance(spec, dict):
        return float(spec or 0.0)
    amount = float(spec.get("amount", 0.0))
    if "pct_of_agi" in spec:
        return min(max(agi * spec["pct_of_agi"], spec["min"]), spec["max"])
    if "sliding" in spec:
        s = spec["sliding"]
        if agi >= s["zero_at"]:
            return 0.0
        return max(0.0, amount if agi <= s["to_income"] else amount - s["rate"] * (agi - s["offset"]))
    if "linear_phaseout" in spec:
        p = spec["linear_phaseout"]
        return amount * (1.0 - min(1.0, max(0.0, agi - p["start"]) / p["width"]))
    if "step_phaseout" in spec:
        return amount * _step_factor(agi, spec["step_phaseout"])
    return amount


def _step_factor(agi: float, phase: dict[str, Any]) -> float:
    """The multiplier of an amount that steps down by fixed increments above an income.

    Parameters
    ----------
    agi:
        Adjusted gross income.
    phase:
        ``{"start", "step", "factors"}``: ``factors[n]`` applies when the excess over ``start`` rounds up to ``n`` steps
        (``n`` = 0 below ``start``); beyond the last factor the multiplier is the last one.

    Returns
    -------
    float
        The factor.

    Raises
    ------
    KeyError
        The phase lacks a field.
    """
    excess = agi - phase["start"]
    n = 0 if excess <= 0 else math.ceil(excess / phase["step"])
    factors = phase["factors"]
    return float(factors[min(n, len(factors) - 1)])


def _deduction_amount(item: dict[str, Any], gross: float, place: dict[str, Any], year: dict[str, Any]) -> float:
    """One extra state deduction of a generic state.

    Parameters
    ----------
    item:
        ``{"type": "fica_capped", "cap"}`` (the employee Social Security and Medicare tax paid, up to a cap) or
        ``{"type": "rent_share", "rate", "cap"}`` (a share of the place's yearly rent, up to a cap).
    gross:
        Yearly wages.
    place:
        The place's parameters (``rent_annual`` for a rent deduction).
    year:
        The year's table.

    Returns
    -------
    float
        The deduction.

    Raises
    ------
    ValueError
        The deduction type is unknown.
    """
    if item["type"] == "fica_capped":
        ss, med = year["federal"]["social_security"], year["federal"]["medicare"]
        paid = between(gross, ss["rate"], 0.0, ss["wage_base"]) + gross * med["rate"]
        return min(paid, float(item["cap"]))
    if item["type"] == "rent_share":
        return min(float(place.get("rent_annual", 0.0)) * item["rate"], float(item["cap"]))
    raise ValueError(f"unknown deduction type {item['type']}")


def _generic_tax(gross: float, spec: dict[str, Any], year: dict[str, Any], place: dict[str, Any]) -> tuple[float, float]:
    """A state's income tax for the states that run on one common recipe.

    Taxable income is the wage base (adjusted gross income, or federal taxable income where the state starts there) minus
    the federal-tax subtraction (Oregon), the standard deduction, the extra deductions (Massachusetts, New Jersey) and the
    personal exemption; the tax is the bands plus a lump sum (Ohio), a surcharge on the top slice (California, Maine,
    Massachusetts), minus the state's credits (personal-exemption credit, Utah's taxpayer credit, Wisconsin's renter
    credit), never below zero.

    Parameters
    ----------
    gross:
        Yearly wages in USD.
    spec:
        The state's spec from ``years[year]["states"]``.
    year:
        The year's table.
    place:
        The place's parameters.

    Returns
    -------
    tuple[float, float]
        ``(tax, taxable income)``; the taxable income is what county and city add-ons read.

    Raises
    ------
    KeyError
        The spec lacks ``brackets``.
    """
    fed = year["federal"]
    base = gross
    if spec.get("base") == "federal_taxable":
        base = max(0.0, gross - float(fed["standard_deduction"]))
    if spec.get("standard_deduction") == "federal":
        std = float(fed["standard_deduction"])
    else:
        std = _standard_deduction(gross, spec.get("standard_deduction", 0.0))
    subtraction = 0.0
    if "federal_tax_subtraction" in spec:
        subtraction = min(_federal_income_tax(gross, fed), _step(spec["federal_tax_subtraction"], gross))
    if "exemption_by_agi" in spec:
        exemption = _step(spec["exemption_by_agi"], gross)
    else:
        exemption = _standard_deduction(gross, spec.get("exemption", 0.0))
    extra = sum(_deduction_amount(d, gross, place, year) for d in spec.get("deductions", []))
    taxable = max(0.0, base - subtraction - std - extra - exemption)
    if gross <= spec.get("no_tax_at_or_below", -1.0):
        return 0.0, taxable
    tax = _schedule_tax(taxable, spec)
    lump = spec.get("lump")
    if lump and taxable > lump["above"]:
        tax += lump["amount"]
    surcharge = spec.get("surcharge")
    if surcharge:
        tax += max(0.0, taxable - surcharge["threshold"]) * surcharge["rate"]
    credit = 0.0
    c = spec.get("credit")
    if c and gross <= c.get("agi_max", math.inf):
        credit += float(c["amount"])
    t = spec.get("taxpayer_credit")
    if t:
        credit += max(0.0, t["rate"] * t["deduction_basis"] - t["phaseout_rate"] * max(0.0, gross - t["phaseout_start"]))
        if gross <= t["deduction_basis"]:
            tax = 0.0
    r = spec.get("renter_credit")
    if r:
        credit += r["rate"] * min(r["rent_share"] * float(place.get("rent_annual", 0.0)), r["cap"])
    return max(0.0, tax - credit), taxable


def _ny_tax(gross: float, spec: dict[str, Any]) -> tuple[float, float]:
    """New York State income tax: the bands, the recapture of the lower brackets' benefit, the household credit.

    Above $107,650 of New York adjusted gross income the benefit of the lower rates is recaptured over a $50,000 phase-in,
    in tiers set by the taxable income (Tax Law s.601(d-5), as the DTF tax computation worksheets 7 to 10 print them):
    ``recapture`` rows are ``[taxable up to, NYAGI where the phase-in starts, base amount, incremental benefit]``.

    Parameters
    ----------
    gross:
        Yearly wages (New York adjusted gross income).
    spec:
        The New York spec.

    Returns
    -------
    tuple[float, float]
        ``(tax, taxable income)``.

    Raises
    ------
    KeyError
        The spec lacks a field.
    """
    taxable = max(0.0, gross - float(spec["standard_deduction"]))
    tax = _schedule_tax(taxable, spec)
    for upper, start, base, incremental in spec["recapture"]:
        if upper is None or taxable <= float(upper):
            if gross > start:
                tax += base + incremental * min(1.0, (gross - start) / spec["recapture_width"])
            break
    credit = _step(spec["household_credit"], gross)
    return max(0.0, tax - credit), taxable


def _ct_tax(gross: float, spec: dict[str, Any]) -> tuple[float, float]:
    """Connecticut income tax: exemption, bands, 2% add-back, benefit recapture, personal credit.

    Parameters
    ----------
    gross:
        Yearly wages (Connecticut adjusted gross income).
    spec:
        The Connecticut spec: ``exemption`` (``amount``, ``start``, ``step``), ``brackets``, ``addback`` and ``recapture``
        step tables, ``credit`` step table of the share of tax forgiven.

    Returns
    -------
    tuple[float, float]
        ``(tax, taxable income)``.

    Raises
    ------
    KeyError
        The spec lacks a field.
    """
    ex = spec["exemption"]
    over = max(0.0, gross - ex["start"])
    exemption = max(0.0, ex["amount"] - ex["step"] * math.ceil(over / ex["step"]))
    taxable = max(0.0, gross - exemption)
    tax = _schedule_tax(taxable, spec) + _step(spec["addback"], gross) + _step(spec["recapture"], gross)
    return max(0.0, tax * (1.0 - _step(spec["credit"], gross))), taxable


def _local_lines(gross: float, year: dict[str, Any], place: dict[str, Any], state_taxable: float) -> list[Line]:
    """The city, county and school-district income or wage taxes a place carries.

    Parameters
    ----------
    gross:
        Yearly wages in USD.
    year:
        The year's table.
    place:
        The place's parameters; ``local`` is a list of ``{"type", ...}`` items, each with its own ``label``, rates and
        ``source``.
    state_taxable:
        The state's taxable income (the base of the Maryland county tax and the Oregon Metro and Multnomah taxes).

    Returns
    -------
    list[Line]
        One A line per local tax.

    Raises
    ------
    ValueError
        A local tax type is unknown.
    """
    lines: list[Line] = []
    for item in place.get("local", []):
        kind, label, src = item["type"], item["label"], item["source"]
        if kind == "wage_tax":
            amount = gross * item["rate"]
        elif kind == "wage_tax_exempt":
            amount = max(0.0, gross - item["exemption"]) * item["rate"]
        elif kind == "fixed_if_pay_over":
            amount = item["amount"] if gross >= item["pay_from"] else 0.0
        elif kind == "monthly_fee":
            amount = item["monthly"] * 12 if gross / 12 >= item["min_monthly_pay"] else 0.0
        elif kind == "taxable_share":
            amount = state_taxable * item["rate"]
        elif kind == "bands_over_taxable":
            amount = bands(state_taxable, item["bands"])
        elif kind == "flat_if_taxable_over":
            amount = item["amount"] if state_taxable > item["over"] else 0.0
        elif kind == "nyc":
            continue  # needs the New York taxable income and credits: ``compute`` handles it
        else:
            raise ValueError(f"unknown local tax type {kind}")
        lines.append(Line("A", label, amount, src))
    return lines


def _nyc_line(gross: float, taxable: float, year: dict[str, Any], src: str) -> Line:
    """New York City resident tax net of the school tax reduction credit.

    Parameters
    ----------
    gross:
        Yearly wages (federal adjusted gross income, which sets who gets the credits).
    taxable:
        New York taxable income, which is also the city's.
    year:
        The year's table; ``local_taxes["nyc"]`` holds the city bands and credits.
    src:
        The source URL of the city tax.

    Returns
    -------
    Line
        The city tax after the credits; negative when the credits exceed it (the caller uses the rest against the state
        tax; the credits are refundable in law, a benefit this module does not pay out).

    Raises
    ------
    KeyError
        The year's table lacks ``local_taxes["nyc"]``.
    """
    nyc = year["local_taxes"]["nyc"]
    tax = _schedule_tax(taxable, nyc)
    credit = 0.0
    if gross <= nyc["fixed_credit_agi_max"]:
        credit += nyc["fixed_credit"]
    if gross <= nyc["rate_reduction_agi_max"]:
        rr = nyc["rate_reduction"]
        credit += taxable * rr["low_rate"] if taxable <= rr["from"] else rr["base"] + rr["rate"] * (taxable - rr["from"])
    return Line("A", "New York City resident income tax (net of school tax credit)", tax - credit, src)


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the US law takes from a single employee's gross pay in one place.

    Parameters
    ----------
    gross:
        Yearly gross pay in USD.
    year:
        The year's table from ``data/law/us.json``.
    place:
        The place's parameters: ``state`` (two-letter code, a key of ``year["states"]``), ``local`` (list of local taxes),
        ``rent_annual`` (yearly rent for the rent-based state deductions).

    Returns
    -------
    list[Line]
        Federal income tax, Social Security, state income tax, local taxes and state payroll programs (A), Medicare
        (health). B has no lines.

    Raises
    ------
    KeyError
        The place has no ``state`` or the year's table lacks a field the law needs.
    ValueError
        A deduction or local-tax type is unknown.
    """
    lines = _federal_lines(gross, year)
    spec = year["states"][place["state"]]
    method = spec.get("method", "generic")
    if method == "none":
        tax, taxable = 0.0, 0.0
    elif method == "ny":
        tax, taxable = _ny_tax(gross, spec)
    elif method == "ct":
        tax, taxable = _ct_tax(gross, spec)
    else:
        tax, taxable = _generic_tax(gross, spec, year, place)
    city: list[Line] = []
    for item in place.get("local", []):
        if item["type"] == "nyc":
            line = _nyc_line(gross, taxable, year, item["source"])
            if line.amount < 0:  # school tax credit above the city tax: the rest is used against the state tax
                tax = max(0.0, tax + line.amount)
                line = Line(line.layer, line.label, 0.0, line.source)
            city.append(line)
    if method != "none":
        lines.append(Line("A", f"{spec['name']} income tax", tax, spec["source"]))
    lines += _local_lines(gross, year, place, taxable) + city
    lines += _payroll_lines(gross, spec, year)
    return lines
