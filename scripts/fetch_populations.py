"""Populations for per-100k rates and absolute counts: every country and every place, from Wikidata.

    python scripts/fetch_populations.py

Writes:
  data/population/countries.json  Each country's population from Wikidata (property P1082): every dated claim by year
                                  and the latest. The items are fixed by id and their English label is checked against
                                  the country name. (The World Bank API, the first choice, answered 502 on 2026-12-17.)
  data/population/places.json     Each place's population from Wikidata, reached through the place's Wikipedia page in
                                  data/geo/places-geo.json: every dated claim by year and the latest; the Wikidata item
                                  and the page are kept. A place without one is a null with the reason.

The site uses these only as denominators: an anti-Jewish crime count ÷ the population of the area it covers, and a crime
rate × the population of its area when the cell carries neither a count nor a population. Every derived number says so.
"""

from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "population"
UA = {"User-Agent": "PlacesComparison-research/1.0 (population denominators; contact via the project repository)"}
COUNTRY_QID = {
    "Austria": "Q40", "Belgium": "Q31", "Bulgaria": "Q219", "Canada": "Q16", "Croatia": "Q224", "Czechia": "Q213", "Denmark": "Q35",
    "Estonia": "Q191", "Finland": "Q33", "France": "Q142", "Germany": "Q183", "Gibraltar": "Q1410", "Greece": "Q41", "Hungary": "Q28",
    "Ireland": "Q27", "Israel": "Q801", "Italy": "Q38", "Japan": "Q17", "Latvia": "Q211", "Lithuania": "Q37", "Luxembourg": "Q32",
    "Moldova": "Q217", "Monaco": "Q235", "Netherlands": "Q55", "Norway": "Q20", "Poland": "Q36", "Portugal": "Q45", "Romania": "Q218",
    "Serbia": "Q403", "Slovakia": "Q214", "Spain": "Q29", "Sweden": "Q34", "Switzerland": "Q39", "United Kingdom": "Q145",
    "United States": "Q30",
}
# English labels that differ from the country name in data/places.json.
LABEL_OK = {"Ireland": ("Ireland", "Republic of Ireland"), "Czechia": ("Czech Republic", "Czechia"),
            "United States": ("United States", "United States of America")}
# Same place, other spelling on Wikipedia.
SPELLING = {"us-westlake-hills", "ch-vandoeuvres", "be-rhode-saint-genese"}
# Places whose coordinates came from OpenStreetMap rather than a Wikipedia page: the page to read instead.
TITLES = {"ie-douglas": "Douglas, Cork", "fr-opio": "Opio", "se-hovas": "Hovås", "dk-holte": "Holte", "pt-birre": "Birre",
          "pt-quinta-da-marinha": "Quinta da Marinha", "it-arcore": "Arcore", "ee-pringi": "Pringi, Harju County",
          "uk-newcastle": "Newcastle upon Tyne", "fr-nancy": "Nancy, France"}


def get(url: str) -> dict:
    """GET a JSON document; on a rate limit (429) wait as asked (or 30 s), on another error retry, five attempts in all.

    Parameters
    ----------
    url:
        The URL.

    Returns
    -------
    dict
        The parsed JSON.

    Raises
    ------
    urllib.error.URLError
        The fifth attempt failed too.
    """
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if attempt == 4:
                raise
            wait = int(e.headers.get("Retry-After") or 0) if e.code == 429 else 0
            time.sleep(max(wait, 30 if e.code == 429 else 5 * (attempt + 1)))
        except Exception:  # noqa: BLE001 - retried, then re-raised
            if attempt == 4:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("unreachable")


def countries(names: list[str]) -> dict:
    """Each country's population claims from Wikidata.

    Parameters
    ----------
    names:
        Country names as in data/places.json.

    Returns
    -------
    dict
        ``{country: {"value", "as_of", "by_year", "source"}}``.

    Raises
    ------
    ValueError
        A fixed item's English label does not match its country (a wrong id).
    """
    ids = [COUNTRY_QID[n] for n in names]
    ents: dict[str, dict] = {}
    for i in range(0, len(ids), 50):
        ents.update(get("https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=claims|labels&languages=en&ids="
                        + "|".join(ids[i:i + 50]))["entities"])
    out = {}
    for n in names:
        e = ents[COUNTRY_QID[n]]
        label = ((e.get("labels") or {}).get("en") or {}).get("value", "")
        if label not in LABEL_OK.get(n, (n,)):
            raise ValueError(f"{n}: item {COUNTRY_QID[n]} is labelled {label!r}")
        by_year = population_claims(e)
        latest = max(by_year) if by_year else None
        out[n] = {"value": by_year[latest] if latest else None, "as_of": latest, "by_year": by_year,
                  "source": f"https://www.wikidata.org/wiki/{COUNTRY_QID[n]}"}
    return out


def population_claims(entity: dict) -> dict[str, int]:
    """Every dated population claim of a Wikidata item, one per year (preferred rank wins a tie).

    Parameters
    ----------
    entity:
        A ``wbgetentities`` entity.

    Returns
    -------
    dict[str, int]
        ``{year: population}`` in year order; empty without dated claims.

    Raises
    ------
    This function does not raise.
    """
    by: dict[str, tuple[int, int]] = {}
    for c in (entity.get("claims") or {}).get("P1082", []):
        if c.get("rank") == "deprecated" or not (c.get("mainsnak") or {}).get("datavalue"):
            continue
        q = (c.get("qualifiers") or {}).get("P585") or []
        t = ((q[0].get("datavalue") or {}).get("value") or {}).get("time") if q else None
        if not t:
            continue
        year = t[1:5]
        rank = 1 if c.get("rank") == "preferred" else 0
        val = int(float(c["mainsnak"]["datavalue"]["value"]["amount"]))
        if year not in by or rank > by[year][0]:
            by[year] = (rank, val)
    return {y: v for y, (_, v) in sorted(by.items())}


def wikidata_population(entity: dict) -> tuple[int, str] | None:
    """The latest population claim of a Wikidata item.

    Parameters
    ----------
    entity:
        A ``wbgetentities`` entity.

    Returns
    -------
    tuple[int, str] | None
        Population and its point in time (``YYYY`` or ``YYYY-MM-DD``), or None without a usable claim.

    Raises
    ------
    This function does not raise.
    """
    claims = [c for c in (entity.get("claims") or {}).get("P1082", []) if c.get("rank") != "deprecated"
              and (c.get("mainsnak") or {}).get("datavalue")]
    if not claims:
        return None
    pref = [c for c in claims if c.get("rank") == "preferred"] or claims

    def when(c: dict) -> str:
        q = (c.get("qualifiers") or {}).get("P585") or []
        t = ((q[0].get("datavalue") or {}).get("value") or {}).get("time") if q else None
        return t[1:11] if t else "0000"

    best = max(pref, key=when)
    amount = int(float(best["mainsnak"]["datavalue"]["value"]["amount"]))
    t = when(best)
    return amount, ("" if t == "0000" else (t[:4] if t.endswith("-00-00") else t))


def covers_row(place: dict, page_title: str | None) -> tuple[bool, str]:
    """Whether the Wikipedia page is the row itself, so its population is the row's.

    A county, region or multi-city row is mapped to one town's page for its map pin (Northern New Jersey → Teaneck);
    that town's population is not the row's.

    Parameters
    ----------
    place:
        The place from data/places.json.
    page_title:
        The Wikipedia page title, or None.

    Returns
    -------
    tuple[bool, str]
        True when the page is the row; else False and why.

    Raises
    ------
    This function does not raise.
    """
    if not page_title:
        return False, "no page"

    def key(x: str) -> str:
        return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower())

    name = place["name"]
    if re.search(r"[–/]| and ", name):
        return False, f"the row '{name}' spans several places; the page is one of them"
    t, n = key(page_title.split(",")[0]), key(re.split(r"[,(]", name)[0])
    if place["id"] in SPELLING or t == n or t.startswith(n) or n.startswith(t):
        return True, ""
    return False, f"the page ({page_title}) is a town inside the row '{name}', not the row"


def places() -> dict:
    """Each place's population from Wikidata through its Wikipedia page.

    Returns
    -------
    dict
        ``{place_id: {"value", "as_of", "source", "wikipedia"} | {"value": None, "gap"}}``.

    Raises
    ------
    urllib.error.URLError
        Wikipedia or Wikidata could not be reached.
    """
    plist = json.loads((ROOT / "data/places.json").read_text(encoding="utf-8"))["places"]
    geo = json.loads((ROOT / "data/geo/places-geo.json").read_text(encoding="utf-8"))["places"]
    titles: dict[str, str] = {}
    for p in plist:
        src = (geo.get(p["id"]) or {}).get("source") or ""
        if p["id"] in TITLES:
            titles[p["id"]] = TITLES[p["id"]]
        elif "wikipedia.org/wiki/" in src:
            titles[p["id"]] = urllib.parse.unquote(src.split("/wiki/", 1)[1]).replace("_", " ")
    # Wikipedia: title -> Wikidata item (following redirects), 50 titles a request.
    qid: dict[str, str] = {}
    norm: dict[str, str] = {}
    ts = sorted(set(titles.values()))
    for i in range(0, len(ts), 50):
        chunk = ts[i:i + 50]
        q = get("https://en.wikipedia.org/w/api.php?action=query&format=json&redirects=1&prop=pageprops&ppprop=wikibase_item&titles="
                + urllib.parse.quote("|".join(chunk)))["query"]
        for n in q.get("normalized", []) + q.get("redirects", []):
            norm[n["from"]] = n["to"]
        for page in q.get("pages", {}).values():
            if "pageprops" in page:
                qid[page["title"]] = page["pageprops"]["wikibase_item"]
        time.sleep(4)

    def resolve(t: str) -> str:
        seen = 0
        while t in norm and seen < 5:
            t, seen = norm[t], seen + 1
        return t

    items = sorted({qid[resolve(t)] for t in titles.values() if resolve(t) in qid})
    ents: dict[str, dict] = {}
    for i in range(0, len(items), 50):
        ents.update(get("https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=claims&ids="
                        + "|".join(items[i:i + 50]))["entities"])
        time.sleep(4)
    out = {}
    for p in plist:
        t = titles.get(p["id"])
        page = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(resolve(t).replace(' ', '_'))}" if t else None
        item = qid.get(resolve(t)) if t else None
        pop = wikidata_population(ents.get(item, {})) if item else None
        ok, why = covers_row(p, resolve(t) if t else None)
        if pop:
            out[p["id"]] = {"value": pop[0], "as_of": pop[1], "by_year": population_claims(ents.get(item, {})),
                            "covers_row": ok, **({"covers_row_note": why} if why else {}),
                            "source": f"https://www.wikidata.org/wiki/{item}", "wikipedia": page,
                            "property": "P1082 (population), latest point in time"}
        else:
            why = ("no Wikipedia page is recorded for this place" if not t else "the Wikipedia page has no Wikidata item" if not item
                   else "its Wikidata item has no population (P1082)")
            out[p["id"]] = {"value": None, "gap": f"No population: {why}.", "wikipedia": page,
                            **({"source": f"https://www.wikidata.org/wiki/{item}"} if item else {})}
    return out


def main() -> int:
    """Fetch and write both files.

    Returns
    -------
    int
        0 on success.

    Raises
    ------
    urllib.error.URLError
        A source could not be reached.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    names = sorted({p["country"] for p in json.loads((ROOT / "data/places.json").read_text(encoding="utf-8"))["places"]})
    c = countries(names)
    (OUT / "countries.json").write_text(json.dumps({"read": date.today().isoformat(), "indicator": "World Bank WDI SP.POP.TOTL, total population",
                                                    "countries": c}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    p = places()
    (OUT / "places.json").write_text(json.dumps({"read": date.today().isoformat(), "places": p}, indent=1, ensure_ascii=False) + "\n",
                                     encoding="utf-8")
    missing_c = [n for n, v in c.items() if v["value"] is None]
    missing_p = [k for k, v in p.items() if v["value"] is None]
    print(f"countries {len(c)} (no data: {missing_c}); places {len(p)} with a population: {len(p) - len(missing_p)}; without: {missing_p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
