"""Canada: federal and provincial income tax, employee CPP (QPP in Quebec) and EI (QPIP in Quebec), and the Ontario Health
Premium. Numbers: ``data/law/ca.json``; the place parameter is the province.

The formulas are CRA's T4127 annual formulas. Taxable income is pay less the additional CPP/QPP contributions (the first
additional 1% and the second additional 4%, which are deductible). Federal and provincial tax is the bracket tax on
taxable income less non-refundable credits at the lowest rate: the basic personal amount (the federal and Manitoba
amounts fall with income), base CPP/QPP, EI (and, federally in Quebec, QPIP), and the Canada employment amount
(federal only). Ontario adds a surtax and a low-income tax reduction; British Columbia a low-income tax reduction credit.
Quebec taxes residents itself: the federal tax is cut by the Quebec abatement, and Revenu Quebec's bracket tax applies
after the deduction for workers, less a credit on its basic amount (which covers QPP, EI and QPIP). The Ontario Health
Premium is a schedule on taxable income and is the only ``health`` line; Quebec's health contribution is paid by the
employer. No law makes an employee pay into a fund of their own, so ``B`` is an empty layer. Manitoba's flat refundable
Renters Affordability Tax Credit is subtracted from A for a Manitoba place (a project decision, see the law file's note),
the engine keeps A at zero or above (``core.floored``), so at very low pay the credit beyond the tax is left out.

Valid for any single-earner salary from CAD 1,000 to 10,000,000. Low-pay and high-pay rules encoded: CPP/QPP basic
exemption of 3,500 and the ceilings (YMPE, YAMPE); EI and QPIP from the first dollar up to their maximum insurable
earnings; the Canada employment amount capped at pay; the federal basic personal amount's phase-down between the 29% and
33% bracket thresholds; Manitoba's basic amount phase-out (200,000 to 400,000); Ontario's tax reduction, surtax and
health-premium schedule; British Columbia's tax reduction credit; non-refundable credits never taking tax below zero.
Nova Scotia's and Alberta's basic amounts are flat for every income (Nova Scotia set its amount at the maximum
regardless of income from 2025: CRA T4032-NS), and Quebec's basic amount is flat.

Not encoded (out of scope for the single earner): refundable benefits and credits other than Manitoba's renter credit
(the Canada Groceries and Essentials Benefit/GST credit, the Canada Workers Benefit, provincial and Quebec
solidarity credits, BC climate action and renter's credits), alternative minimum tax, Alberta's K5P (cannot apply, see
the law file), the Ontario tax reduction's dependant amount (nil here), and anything that needs deductions, other income
or dependants.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands, between

LAYERS = ("A", "B", "health")


def federal_basic_amount(net_income: float, fed: dict[str, Any]) -> float:
    """The federal basic personal amount, reduced for high net income.

    Parameters
    ----------
    net_income:
        Net income (taxable income before any other deduction), in CAD.
    fed:
        The federal table: ``bpa_max``, ``bpa_min``, ``bpa_phase_from``, ``bpa_phase_to``.

    Returns
    -------
    float
        The maximum amount up to the 29% bracket threshold, the minimum from the 33% threshold, and a straight line
        between them, rounded to the cent.

    Raises
    ------
    KeyError
        The table lacks a field.
    """
    low, high = float(fed["bpa_phase_from"]), float(fed["bpa_phase_to"])
    top, bottom = float(fed["bpa_max"]), float(fed["bpa_min"])
    if net_income <= low:
        return top
    if net_income >= high:
        return bottom
    return round(top - (net_income - low) * (top - bottom) / (high - low), 2)


def manitoba_basic_amount(net_income: float, mb: dict[str, Any]) -> float:
    """Manitoba's basic personal amount, phased out between two net incomes.

    Parameters
    ----------
    net_income:
        Net income, in CAD.
    mb:
        Manitoba's table: ``bpa_max``, ``bpa_phase_from``, ``bpa_phase_to``.

    Returns
    -------
    float
        The full amount up to the first income, nil from the second, a straight line between, rounded to the cent.

    Raises
    ------
    KeyError
        The table lacks a field.
    """
    low, high = float(mb["bpa_phase_from"]), float(mb["bpa_phase_to"])
    top = float(mb["bpa_max"])
    if net_income <= low:
        return top
    if net_income >= high:
        return 0.0
    return round(top - (net_income - low) * top / (high - low), 2)


def ontario_health_premium(taxable: float, schedule: list[list[float | None]]) -> float:
    """The Ontario Health Premium on taxable income.

    Parameters
    ----------
    taxable:
        Taxable income, in CAD.
    schedule:
        Rows ``[upper, rate, base, cap]`` in rising order: within a row the premium is ``base + rate × (income − the
        previous row's upper)``, never above ``cap``; the first row (up to 20,000) is nil.

    Returns
    -------
    float
        The premium.

    Raises
    ------
    KeyError
        Not raised; kept for symmetry with the other helpers.
    """
    lower = 0.0
    for upper, rate, base, cap in schedule:
        if upper is None or taxable <= float(upper):
            return min(float(cap), float(base) + float(rate) * max(0.0, taxable - lower))
        lower = float(upper)
    return 0.0


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Canadian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in CAD.
    year:
        The year's table from ``data/law/ca.json``.
    place:
        The place's parameters: ``province`` is the two-letter code of the province of residence (``ON``, ``QC``, ``AB``,
        ``BC``, ``MB``, ``NS``).

    Returns
    -------
    list[Line]
        Federal and provincial income tax, CPP/QPP, EI and QPIP (A), the Ontario Health Premium (health). A line is
        omitted where it does not apply.

    Raises
    ------
    KeyError
        The place has no ``province``, the year's table has no such province, or a field is missing.
    """
    code = place["province"]
    prov = year["provinces"][code]
    fed, cpp, ei, qpip, src = year["federal"], year["cpp"], year["ei"], year["qpip"], year["sources"]
    quebec = code == "QC"

    base_cpp = between(gross, cpp["qpp_base_rate"] if quebec else cpp["base_rate"], cpp["exemption"], cpp["ympe"])
    extra_cpp = (between(gross, cpp["first_additional_rate"], cpp["exemption"], cpp["ympe"])
                 + between(gross, cpp["second_additional_rate"], cpp["ympe"], cpp["yampe"]))
    ei_amount = min(gross, ei["max_insurable"]) * (ei["quebec_rate"] if quebec else ei["rate"])
    qpip_amount = min(gross, qpip["max_insurable"]) * qpip["rate"] if quebec else 0.0
    taxable = max(0.0, gross - extra_cpp)

    federal_credits = fed["lowest_rate"] * (federal_basic_amount(taxable, fed) + base_cpp + ei_amount + qpip_amount
                                            + min(gross, fed["canada_employment_amount"]))
    federal = max(0.0, bands(taxable, fed["bands"]) - federal_credits)
    if quebec:
        federal *= 1 - fed["quebec_abatement"]

    lines = [Line("A", f"Federal income tax{' (after the Quebec abatement)' if quebec else ''}", federal, src["federal"])]

    health = 0.0
    if quebec:
        worker = min(prov["worker_deduction_rate"] * gross, prov["worker_deduction_max"])
        provincial = max(0.0, bands(max(0.0, taxable - worker), prov["bands"]) - prov["credit_rate"] * prov["bpa"])
        lines.append(Line("A", "Quebec income tax", provincial, src["quebec"]))
    else:
        lowest = prov["bands"][0][1]
        basic = manitoba_basic_amount(taxable, prov) if code == "MB" else prov["bpa"]
        t4 = max(0.0, bands(taxable, prov["bands"]) - lowest * (basic + base_cpp + ei_amount))
        label = f"{prov['name']} income tax"
        if code == "ON":
            sur = prov["surtax"]
            surtax = (sur["first_rate"] * max(0.0, t4 - sur["first_threshold"])
                      + sur["second_rate"] * max(0.0, t4 - sur["second_threshold"]))
            reduction = max(0.0, min(t4 + surtax, 2 * prov["tax_reduction_base"] - (t4 + surtax)))
            provincial = max(0.0, t4 + surtax - reduction)
            label = "Ontario income tax (with surtax, after the tax reduction)"
            health = ontario_health_premium(taxable, prov["health_premium"])
        elif code == "BC":
            red = prov["tax_reduction"]
            credit = max(0.0, red["max"] - max(0.0, taxable - red["threshold"]) * red["factor"])
            provincial = max(0.0, t4 - min(t4, credit))
        else:
            provincial = t4
        lines.append(Line("A", label, provincial, src[{"AB": "alberta", "BC": "british_columbia", "MB": "manitoba",
                                                        "NS": "nova_scotia", "ON": "ontario"}[code]]))

    lines.append(Line("A", "Quebec Pension Plan contributions" if quebec else "Canada Pension Plan contributions",
                      base_cpp + extra_cpp, src["cpp_ei"]))
    lines.append(Line("A", "Employment Insurance premiums", ei_amount, src["cpp_ei"]))
    if quebec:
        lines.append(Line("A", "Quebec Parental Insurance Plan premiums", qpip_amount, src["quebec_qpp_ei_qpip"]))
    if code == "MB":
        lines.append(Line("A", "Manitoba Renters Affordability Tax Credit (refundable)", -float(prov["renters_credit"]),
                          src["manitoba_credits"]))
    if code == "ON":
        lines.append(Line("health", "Ontario Health Premium", health, src["ontario"]))
    return lines
