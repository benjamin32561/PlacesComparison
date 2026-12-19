"""France: impôt sur le revenu (barème, 10% expense allowance, décote, CEHR; one part), employee social contributions,
CSG/CRDS, the employee's AGIRC-ARRCO complementary pension, and the Alsace-Moselle local health contribution.
Numbers: ``data/law/fr.json``.

Income tax is charged on pay net of the deductible employee contributions (old-age insurance, AGIRC-ARRCO, the
Alsace-Moselle contribution, and the deductible 6.8 points of CSG), less the 10% allowance (between its floor and its
cap). The scale applies to that net taxable income; décote reduces a small tax; the exceptional high-income
contribution (CEHR) is added above its thresholds. CSG and CRDS are charged on 98.25% of pay (all of pay above four
times the social-security ceiling). The AGIRC-ARRCO contribution (B) is the employee's share of tranche 1 (up to the
ceiling) and tranche 2 (the ceiling to eight times it), plus the exceptional equilibrium contribution (CET) when pay
exceeds the ceiling. The Alsace-Moselle regime (``health``) is 1.30% of uncapped pay, for workplaces in Haut-Rhin,
Bas-Rhin and Moselle only.

Across the range of pay: the expense allowance has its floor (509) and cap (14,555), décote lowers a small tax to
zero, the high-income contribution (CEHR) starts above 250,000 of taxable income, and AGIRC-ARRCO tranche 2 and the
CET stop at eight times the ceiling. Not encoded: the contribution différentielle (a 20% minimum rate on very high
incomes, which a salary taxed at the scale already exceeds), the APEC contribution of 0.024% for cadres (not in the
stored cells), the rule that a tax below the collection threshold (CGI art. 1657) is not collected, and every
means-tested benefit or credit (prime d'activité, etc.), none of which is a tax or contribution on the salary.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands, between

LAYERS = ("A", "B", "health")


def agirc_arrco(gross: float, year: dict[str, Any]) -> float:
    """The employee's AGIRC-ARRCO contribution (call rate included).

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        Tranche 1 and tranche 2 (each with its equilibrium contribution) plus the CET when pay exceeds the ceiling.

    Raises
    ------
    KeyError
        The table lacks an ``agirc_arrco`` field or the ceiling.
    """
    ceiling = float(year["social_security_ceiling"])
    a = year["agirc_arrco"]
    upper = ceiling * float(a["tranche_2_upper_ceilings"])
    total = between(gross, a["tranche_1_rate"] + a["ceg_tranche_1_rate"], 0.0, ceiling)
    total += between(gross, a["tranche_2_rate"] + a["ceg_tranche_2_rate"], ceiling, upper)
    if gross > ceiling:
        total += between(gross, a["cet_rate"], 0.0, upper)
    return total


def income_tax(taxable: float, year: dict[str, Any]) -> float:
    """Income tax for one part: the scale, then décote, then the high-income contribution.

    Parameters
    ----------
    taxable:
        Net taxable income (pay after deductible contributions and the expense allowance), in EUR.
    year:
        The year's table.

    Returns
    -------
    float
        The scale's tax less décote (never below zero), plus the exceptional high-income contribution.

    Raises
    ------
    KeyError
        The table lacks ``income_tax_bands``, ``decote`` or ``high_income_contribution``.
    """
    tax = bands(taxable, year["income_tax_bands"])
    d = year["decote"]
    if tax <= float(d["threshold"]):
        tax = max(0.0, tax - max(0.0, float(d["base"]) - float(d["rate"]) * tax))
    return tax + bands(taxable, year["high_income_contribution"])


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a French employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in EUR.
    year:
        The year's table from ``data/law/fr.json``.
    place:
        The place's parameters: ``alsace_moselle`` is true for a workplace in Haut-Rhin, Bas-Rhin or Moselle.

    Returns
    -------
    list[Line]
        Income tax, old-age insurance, CSG and CRDS (A), AGIRC-ARRCO (B), the Alsace-Moselle contribution (health,
        only there).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    ceiling = float(year["social_security_ceiling"])
    oa = year["old_age"]
    cc = year["csg_crds"]
    old_age = between(gross, oa["capped_rate"], 0.0, ceiling) + gross * oa["uncapped_rate"]
    full_from = ceiling * float(cc["full_base_above_ceilings"])
    csg_base = min(gross, full_from) * float(cc["base_share"]) + max(0.0, gross - full_from)
    local = gross * float(year["alsace_moselle_rate"]) if place.get("alsace_moselle") else 0.0
    complementary = agirc_arrco(gross, year)
    net = max(0.0, gross - old_age - complementary - local - csg_base * float(cc["csg_deductible_rate"]))
    pe = year["professional_expenses"]
    allowance = min(net, min(float(pe["maximum"]), max(float(pe["minimum"]), net * float(pe["rate"]))))
    lines = [
        Line("A", "Impôt sur le revenu (1 part, with décote and CEHR)", income_tax(net - allowance, year), src["income_tax"]),
        Line("A", "Cotisation vieillesse salariale (plafonnée + déplafonnée)", old_age, src["old_age"]),
        Line("A", "CSG", csg_base * float(cc["csg_rate"]), src["csg_crds"]),
        Line("A", "CRDS", csg_base * float(cc["crds_rate"]), src["csg_crds"]),
        Line("B", "Retraite complémentaire AGIRC-ARRCO, part salariale", complementary, src["agirc_arrco"]),
    ]
    if local:
        lines.append(Line("health", "Régime local d'assurance maladie d'Alsace-Moselle", local, src["alsace_moselle"]))
    return lines
