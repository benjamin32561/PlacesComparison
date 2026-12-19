"""The guards the site keeps: everything else was proved once and deleted.

1. Security: the docs route serves only the allow-listed markdown files; any other slug, including a path, is a 404.
2. Data integrity: every money figure in /api/values is the domain cell converted at the policy rate, never re-derived;
   a suburb's reference shows its nearest city's cell.
3. Data integrity: each country's income-law module reproduces its golden cases (data/law/golden/<country>.json): the
   stored, sourced figures and official calculators' results, to the cent.

Run from api/:  python -m pytest -q tests
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from places_api.cells import resolve
from places_api.income.core import compute
from places_api.main import create_app

DATA = Path(__file__).resolve().parents[2] / "data"
GOLDEN = [(f.stem, i, case) for f in sorted((DATA / "law" / "golden").glob("*.json"))
          for i, case in enumerate(json.loads(f.read_text(encoding="utf-8"))["cases"])]


@pytest.fixture(scope="module")
def client() -> TestClient:
    """An API client over the project's real data.

    Returns
    -------
    TestClient
        A client for a fresh app.
    """
    return TestClient(create_app())


@pytest.mark.parametrize("slug", ["../README", "..%2FREADME", "..%2F..%2Fdata%2Fplaces", "README.md", "etc-passwd", "x" * 90])
def test_docs_route_serves_only_the_allow_list(client: TestClient, slug: str) -> None:
    """A slug that is not an allow-listed document is a 404, whatever it looks like.

    Parameters
    ----------
    client:
        The API client.
    slug:
        A slug that must not resolve.
    """
    assert client.get(f"/api/docs/{slug}").status_code == 404


def test_values_are_domain_cells_at_the_policy_rate(client: TestClient) -> None:
    """Rent per m² equals its USD cell; every basket line equals its till price ÷ the policy rate of its currency.

    The stored rows are resolved first, so a suburb's reference must show its nearest city's cell.

    Parameters
    ----------
    client:
        The API client.
    """
    values = client.get("/api/values").json()
    rates = json.loads((DATA / "fx" / "policy.json").read_text(encoding="utf-8"))["rates"]
    places = json.loads((DATA / "places.json").read_text(encoding="utf-8"))["places"]
    rent = resolve(json.loads((DATA / "domains" / "rent.json").read_text(encoding="utf-8"))["places"], places)
    till = resolve(json.loads((DATA / "domains" / "till.json").read_text(encoding="utf-8"))["places"], places)
    checked = 0
    for pid, row in values.items():
        cell = rent[pid]["rent_per_m2_month_usd"]
        if cell.get("value") is not None:
            assert row["rent_m2"]["v"] == pytest.approx(cell["value"], abs=0.005), pid
            checked += 1
        for sku, c in (till[pid].get("skus") or {}).items():
            if c.get("value") is None:
                continue
            cur = c.get("currency") or till[pid].get("currency") or "USD"
            assert row[f"sku_{sku}"]["v"] == pytest.approx(c["value"] / rates[cur], rel=1e-4, abs=6e-5), (pid, sku)  # API rounds to 4 decimals
            checked += 1
    assert checked > 10000


@pytest.mark.parametrize("country,index,case", GOLDEN, ids=[f"{c}-{i}-{k['place']}" for c, i, k in GOLDEN])
def test_income_law_reproduces_golden_cases(country: str, index: int, case: dict) -> None:
    """A country's law module gives each golden case's amounts, layer by layer, to the cent.

    Parameters
    ----------
    country:
        The law file's prefix (``uk``).
    index:
        The case's position in its golden file.
    case:
        ``{"place", "gross" (local currency), "<layer>": expected amount, "source"}``.
    """
    law = json.loads((DATA / "law" / f"{country}.json").read_text(encoding="utf-8"))
    income = compute(case["place"], case["gross"], law)
    for layer in ("A", "B", "health"):
        if layer in case:
            assert income.total(layer) == pytest.approx(case[layer], abs=0.01), (case["place"], layer, income.how(layer))
