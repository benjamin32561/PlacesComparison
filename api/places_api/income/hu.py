"""Hungary: the 15% personal income tax, the employee's pension and labour-market contributions, and the health share of the
employee's social security contribution. Numbers: ``data/law/hu.json``.

The personal income tax is a flat rate on the whole wage (the contributions are not deductible). The employee's social
security contribution of 18.5% has no ceiling and is split by law into pension, health and labour market; the health
share is its own layer and the other two go to ``A`` with the tax. There is no local income tax and no mandatory
individual pension account, so ``B`` has no lines.
"""

from __future__ import annotations

from typing import Any

from .core import Line

LAYERS = ("A", "B", "health")


def compute(gross: float, year: dict[str, Any], place: dict[str, Any]) -> list[Line]:
    """The lines the law takes from a Hungarian employee's gross pay.

    Parameters
    ----------
    gross:
        Yearly gross pay in HUF.
    year:
        The year's table from ``data/law/hu.json``.
    place:
        The place's parameters (none: the law is national and there is no municipal income tax).

    Returns
    -------
    list[Line]
        Personal income tax, pension contribution and labour-market contribution (A); no B line; the health share of the
        social security contribution (health).

    Raises
    ------
    KeyError
        The year's table lacks a field the law needs.
    """
    src = year["sources"]
    c = year["contribution"]
    return [
        Line("A", "Personal income tax (szja)", gross * year["income_tax"]["rate"], src["income_tax"]),
        Line("A", "Pension contribution (nyugdíjjárulék)", gross * c["pension"], src["contribution"]),
        Line("A", "Labour-market contribution (munkaerőpiaci járulék)", gross * c["labour_market"], src["contribution"]),
        Line("health", "Health insurance contribution (egészségbiztosítási járulék, 7%)", gross * c["health"],
             src["contribution"]),
    ]
