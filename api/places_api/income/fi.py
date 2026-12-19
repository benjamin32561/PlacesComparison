"""Finland: state and municipal income tax, Yle tax, unemployment insurance (A), the employee's TyEL pension (B), and the
two sickness-insurance contributions (health). Numbers: ``data/law/fi.json``.

Wages less the work-expense deduction and the employee's TyEL, unemployment and sickness-allowance contributions give the
pure earned income. The basic deduction (falling with income) takes it to the taxable income that state tax, municipal
tax and the medical-care contribution are charged on. The earned-income credit is taken off state tax first, then off
municipal tax and the medical-care contribution in proportion to them. Yle tax is charged on the pure earned income
above a limit up to a cap, and no credit reduces it. The person is not a church member (no church tax), is under 53
for TyEL, and has wages only.

Not encoded (the law has them, the single earner does not use them): the church tax, the increased TyEL rate from age
53, the child supplement of the earned-income credit, the deductions for commuting costs, union fees and household
expenses, and Åland's own rules. Health care is publicly funded; only the two contributions above are payments set as a
share of pay.
"""

from __future__ import annotations

from typing import Any

from .core import Line, bands

LAYERS = ("A", "B", "health")


def basic_deduction(pure_income: float, table: dict[str, Any]) -> float:
    """The basic deduction (perusvähennys).

    Parameters
    ----------
    pure_income:
        Pure earned income in EUR.
    table:
        The year's ``basic_deduction`` table: ``max`` and ``rate``.

    Returns
    -------
    float
        ``max`` reduced by ``rate`` of the income above ``max``, never below zero and never above the income.

    Raises
    ------
    KeyError
        The table lacks ``max`` or ``rate``.
    """
    top = float(table["max"])
    return min(pure_income, max(0.0, top - float(table["rate"]) * max(0.0, pure_income - top)))


def earned_income_credit(wages: float, pure_income: float, table: dict[str, Any]) -> float:
    """The earned-income credit (työtulovähennys).

    Parameters
    ----------
    wages:
        Wage income in EUR.
    pure_income:
        Pure earned income in EUR.
    table:
        The year's ``earned_income_credit`` table.

    Returns
    -------
    float
        ``rate × wages`` up to the maximum, less ``reduction_rate`` of the pure earned income between ``reduction_from``
        and ``reduction_to`` (the reduction stops growing at the upper limit); never below zero.

    Raises
    ------
    KeyError
        The table lacks a field the credit needs.
    """
    top = min(float(table["max"]), float(table["rate"]) * wages)
    span = min(pure_income, float(table["reduction_to"])) - float(table["reduction_from"])
    return max(0.0, top - float(table["reduction_rate"]) * max(0.0, span))


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Finnish employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross wages in EUR.
    year:
        The year's table from ``data/law/fi.json``.
    place:
        The place's parameters: ``municipal_rate``, the municipality's income-tax rate as a fraction.

    Returns
    -------
    list[Line]
        State tax, municipal tax, Yle tax and unemployment insurance (A); TyEL (B); the medical-care and sickness-allowance
        contributions (health).

    Raises
    ------
    KeyError
        The year's table or the place lacks a field the law needs.
    """
    src = year["sources"]
    doc = src["withholding_decision"]
    tyel = float(year["tyel_rate"]) * gross
    unemployment = float(year["unemployment_rate"]) * gross
    da = year["daily_allowance"]
    daily = float(da["rate"]) * gross if gross >= float(da["minimum_wages"]) else 0.0
    pure = max(0.0, gross - min(float(year["work_expense_deduction"]), gross) - tyel - unemployment - daily)
    taxable = max(0.0, pure - basic_deduction(pure, year["basic_deduction"]))
    state = bands(taxable, year["state_tax_bands"])
    municipal = float(place["municipal_rate"]) * taxable
    medical = float(year["medical_care_rate"]) * taxable
    credit = earned_income_credit(gross, pure, year["earned_income_credit"])
    from_state = min(credit, state)
    rest = min(credit - from_state, municipal + medical)
    share = rest / (municipal + medical) if municipal + medical > 0 else 0.0
    yle = year["yle_tax"]
    yle_tax = min(float(yle["max"]), float(yle["rate"]) * max(0.0, pure - float(yle["from"])))
    return [
        Line("A", "Valtion tulovero (state income tax, after the earned-income credit)", state - from_state, src["state_scale"]),
        Line("A", "Kunnallisvero (municipal income tax, after the credit's remainder)", municipal * (1 - share),
             src["municipal_rates"]),
        Line("A", "Yleisradiovero (Yle tax)", yle_tax, doc),
        Line("A", "Työttömyysvakuutusmaksu (employee unemployment insurance)", unemployment, doc),
        Line("B", "TyEL työeläkemaksu (employee pension contribution)", tyel, doc),
        Line("health", "Sairaanhoitomaksu (medical-care contribution)", medical * (1 - share), doc),
        Line("health", "Päivärahamaksu (sickness-allowance contribution)", daily, doc),
    ]
