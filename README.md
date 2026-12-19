# PlacesComparison

One project, one board. Restarted 2026-08-14 with 50 cities. On 2026-12-08 the RelocationResearch folder was merged in: 177 cities, 106 suburbs, eleven topics. The folder was deleted on 2026-12-09 after a cell-by-cell check (see `docs/merge-2026-12-08.md`); this project is the only copy.

## Look at it: the Places site

```
conda env create -f environment.yml     # once: Python 3.12, FastAPI, uvicorn
cd web && npm install && cd ..          # once: Node 22
conda run -n places python dev.py
```

Then open http://127.0.0.1:5180. `dev.py` starts the read API on port 8710 (`api/`, FastAPI) and the web app on 5180 (`web/`, React + Vite, which proxies `/api` to the API). Ctrl+C stops both. The API reads `data/` on every request that follows a change, so a fill shows up on the next page load without a restart.

Every value on the site opens its evidence: source, read date, note and estimate kind; a derived number (a count from a rate, a rate from a count, a basket total, the basket tax, a tax rate on a basket line) also says how it was made. `nat` marks one figure for a whole country, the same number for every place there (a national hate-crime count, national VAT, a national webshop price); `shared` marks the same figure from the same source for several places. `est` marks an estimate: the nearest city's figure for a suburb, a wider official area, a connection built from published schedules, or a one-bed rent ÷ 45 m². Tel Aviv is the reference on every page; teal is below it and plum above, and neither colour means better or worse. Differences from Tel Aviv show in each measure's units or as a percentage (sidebar switch). Press `/` to find a place, measure or page. The zone filter and the cities/suburbs switch in the sidebar apply to every page. So does the salary box in the sidebar (whole dollars, $1,000 to $10,000,000, default $180,000, applied on Enter or when you leave the box, remembered): income tax A, forced savings B, income-based health and the shares of gross are computed from the law at that salary, and the Money page, the place page's money section and Compare scale to it. A country whose law is not encoded yet shows a gap at any other salary.

| Page | What it shows |
|------|---------------|
| Board | Every place against Tel Aviv on the chosen measures, grouped by theme. Three modes: values, the difference against Tel Aviv, or a strip per cell showing where the value sits among all cities. Sort by any column, choose the columns, tick places for Compare. Each value carries a small evidence-grade mark (three bars: strong, fair or weak; the tooltip says why, such as "strong: 3 venues"); the sidebar switch "Hide weak evidence" turns every weak value into a gap on every page. |
| Place | One place against Tel Aviv: a one-view profile (percent difference per measure), a strip per measure by theme, the year at the chosen salary as a table and a waterfall, the flight as a boarding card, climate bands, the 44-line basket as a dot chart against Tel Aviv, its suburbs, and every field of every topic with its source. |
| Map | Every place coloured by any measure, routes from each departure airport to Tel Aviv, framing presets, and a ranked side list. |
| Measures | One measure across every place: a swarm by zone, a histogram, where the values come from (measured or estimate), a ranking, and the places without a value grouped by the reason. |
| Relations | Any measure against any other, linear or log, with presets; Tel Aviv is the crosshair. |
| Compare | Up to six pinned places beside Tel Aviv: money as stacked bars, then a strip per measure with a dot per place, values and differences. |
| Money | Where the salary goes for every place ($180,000 unless you change it in the sidebar; income tax A, forced savings B, renter levy E, basket tax D, health bills, the 45 m² flat), as stacked bars and a table. "Hide weak evidence" also drops weak parts (they count as missing). Each part is a switch; groceries, eating out and clothes (a year of that part of the basket at the till) are three more parts, off by default. Places with a part that has no value are left out of the ranking by default. |
| Basket | The basket in its parts (groceries, eating out, clothes, the whole basket), a year at the till against Tel Aviv; the 44 lines as a heatmap of every city; one line across places; one place's basket with the tax on every line (VAT in the price, or sales tax / GST / HST added at the till) and the price on the shelf and at the till. |
| Your lens | The owner's private weights and preferred directions, giving a private ordering. The rest of the site never ranks places. |
| Sources & coverage | Measured, estimated and missing values by measure and by topic, and the publishers behind the numbers. |
| Methods | This README, the product and design notes, the method for each topic, and the rules and decisions, rendered. |

Coordinates are in `data/geo/places-geo.json`: Wikipedia/Wikidata, with Nominatim for 13 places and OurAirports for the airports. Country outlines are Natural Earth via world-atlas (`web/src/assets/countries-50m.json`).

Build the web app for production with `cd web && npm run build` (strict type-check, then `web/dist/`).

Or run it in Docker (`docker/`): `docker compose -f docker/compose.yml -f docker/compose.dev.yml up --build` mounts the working tree (data edits show on the next page load, code reloads); `docker compose -f docker/compose.yml -f docker/compose.prod.yml up --build -d` runs the images as built, with data and docs copied in (rebuild after a data change). Either way, open http://localhost:5180 (`WEB_PORT` changes it). `.dockerignore` lets only the files the API and the web app read into the build.

## Check it

```
python scripts/verify.py
```

Errors (exit 1): a missing row or field, a cell that breaks the one cell schema (`api/places_api/cells.py`: a value needs a source, a null needs a gap, method fields such as `price_kind` and `estimate_kind` take values from fixed lists), a reference on a city or to a city field that does not exist, an unexplained zero on something a resident pays, a place without exactly one basket tax rule, a filled used-car price, a suburb value that does not name the suburb, Israel flights that are not `destination`, antisemitism inside crime, healthcare inside tax, or anything about schools. Advisories (printed, grouped, never fail): in a field that is local by nature (rent, climate, a city's own crime rates), two cities with the same value from the same source whose note does not name the city.

The API keeps two guards, run from `api/` with `python -m pytest -q tests`: the docs route serves only the allow-listed documents, and every money figure the API serves equals the domain cell (for a suburb's reference, its city's cell) at the policy rate.

Researched cells go in through `python scripts/fill_cells.py patch.json`: every cell must pass the cell schema; it replaces a sourced value only with a stated reason (`corrects`) and a named gap only with `"replaces": "gap"`; one writer runs at a time (a lock file) and files are replaced atomically, so the API never reads a half-written file; every change is logged to `data/domains/_fill-log.jsonl`, and the patch is rolled back if the checker fails.

## Where things are

| Path | What |
|------|------|
| `api/places_api/` | The read API: `store.py` (data files, versioned by modification time), `catalog.py` (the measures), `values.py` (one number per place and measure, its scope, money, the basket at the till and the basket tax D, coverage), `derived.py` (tax rules per place, the tax inside a price, counts from rates, rates from counts), `main.py` (routes, ETags). |
| `web/src/` | The web app: `pages/` (one file per page), `charts/` (d3 charts drawn by React), `components/` (shell, evidence sheet, palette, marks), `lib/`, `store/ui.ts` (persisted interface state). |
| `PRODUCT.md`, `DESIGN.md` | What the site is for, and its design system. |
| `data/places.json` | Membership: 177 cities, 106 suburbs. A suburb's `parent_id` is its nearest city. |
| `data/domains/*.json` | Values, one file per topic, keyed by place id. Every cell is `{"value": …, "source": …}` or `{"value": null, "gap": "…"}`; a suburb with no reading of its own holds `{"inherit": "parent"}`, which the API resolves to its nearest city's current cell (`api/places_api/cells.py`). |
| `data/law/{country}.json`, `data/law/golden/` | The income law's numbers per country and tax year (rates, bands, thresholds, credits, each with its official source; per-place parameters such as a US city tax or a Swiss commune multiplier), and the cases each country's module must reproduce. The logic is `api/places_api/income/`. |
| `data/fx/policy.json` | FX for the USD lines: each central bank's official rate for 2026-12-07 (refreshed 2026-12-09); the bank files are in `data/sources/fx-2026-12-07/`. |
| `data/tax/basket.json`, `data/tax/basket_rules.json` | The 44-line basket (the Toronto SKU set), and the VAT or sales-tax rule of every place (one rule per jurisdiction, naming its places). The basket tax D is computed from these when read. |
| `data/population/` | Population denominators for per-100k rates and counts: every country and place from Wikidata (P1082, every dated claim), written by `scripts/fetch_populations.py`. A place whose Wikipedia page is a town inside a wider row (a county, a region) is marked `covers_row: false` and never used. |
| `data/sources/` | Local copies of source files: WMO Israel normals, GeoNames cities5000, the central banks' FX files, The Economist's Big Mac index; their publishers and terms in `ATTRIBUTION.md`. |
| `docs/places.md` | The place list in reading order. |
| `docs/domains.md`, `docs/methods/` | What each topic is and how it is collected. |
| `docs/methods/*.md` | The method per topic (tax, rent, crime, cars, place facts, basket prices). `docs/scope.md` and `docs/decisions.md` record what changed on 2026-12-08; `docs/redesign-2026-12.md` the redesign. |
| `docs/move-search.md` | Why the extra places are on the list. |
| `docs/merge-2026-12-08.md`, `docs/gap-work-2026-12.md` | What the merge did; what gap work has been done and what it found. |
| `research/` | The research pipeline: briefs for agents, patch review, quote check, filter and apply tools, headless-browser helpers (see research/README.md). |

The December 2026 redesign (one store, values derived when read, one cell schema, the income law in code) is recorded in `docs/redesign-2026-12.md`.

## Licence

Code: MIT (`LICENSE`). Data: CC BY 4.0 (`data/LICENSE`); third-party files in `data/sources/` keep their publishers' terms (`data/sources/ATTRIBUTION.md`). Nothing here is tax, legal or financial advice.
