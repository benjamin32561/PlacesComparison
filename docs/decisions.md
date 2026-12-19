# V1 decisions log

Everything locked for the restart (2026-08-14). `0old/` is untrusted. Specs: `scope.md`, `methods/tax.md`.

## 2026-12-08 — one project

| Decision | Lock |
|----------|------|
| Project | RelocationResearch is merged into PlacesComparison. This folder holds membership (`data/places.json`), values (`data/domains/*.json`), and the one board (since 2026-12-17 the Places site, `api/` + `web/`; before that `compare.html`). No second board, no mode flag. |
| Archive | The original 50 keep their numbers (`data/places/`, `data/snapshots/`, `data/till/prices.json`). A domain cell copied from there must equal it; `verify.py` fails otherwise. The merge found 0 disagreements. |
| Scope | Flights to TLV, healthcare, climate, antisemitism are in. Schools stay out. Nothing is scored. |
| Places | 177 cities, 106 suburbs (`docs/places.md`). The tech-R&D filter no longer removes a place. |
| Cell | A sourced value, or a null with a gap naming the missing statute, table, or page. `not_collected` marks a cell nobody has read a source for. A missing key fails. A number with no source fails. |
| Zero | Only when a statute or published table says the resident pays 0, and the cell says so. |
| Copying | Never copy another city's stored number. A national price may be read again for a city; the note says it was read for that city. |
| Suburbs | Never take the parent's number. Law cells (tax, VAT, healthcare) may be filled by reading the statute for the suburb itself, including its own municipal/commune/county layer; the note names the suburb. Rent, crime, tills, and cars stay gaps unless a source names the suburb. |
| Basket | Complete = all 44 lines priced (Toronto SKU set). `uniqlo_tee` may instead be a sourced `no_store` gap. D stays null until complete. |
| Rent | Per m², 1-bed per month, and whole-unit per month are separate measures. Nothing is converted between them. |
| Wider geography | A metro, county, or police-region figure is not stored as a city's figure. Cells that did were converted to gaps on 2026-12-08 (list in `docs/merge-2026-12-08.md`). |
| Used cars | Empty until a listing rule exists. |
| VAT | Computed only from a printed amount or rate. No sale prices, no average of two medians, no theft as burglary. |

## Why restart

The previous method mixed layers (OECD average-wage as “your tax”, VAT diluted with rent as if the rate were 12%, Israel-shaped leftover×18% applied everywhere, city averages as crime peers, suburbs that were other cities). Decisions below exist so we don’t rebuild that.

## Scenario

| Decision | Lock |
|----------|------|
| Gross | **$180,000 USD** everywhere (same offer, different city) |
| Filing | **Single** (local equivalent). Married-joint = later sensitivity only |
| Age | **27** (for age-banded rules: CH BVG, youth SSC, etc.) |
| Household story | Irrelevant to the lifestyle narrative; we still need a filing status for tax tables |
| FX | Locked file `data/fx/policy.json` per snapshot; no live rates mid-run |
| Baseline | Gush Dan / Tel Aviv-class on every metric |
| Output | Raw numbers + charts. **No winner / optimizer** |
| Scope geography | **US, EU, Israel only** |
| Place filter | Real **tech R&D** city (Big Tech or equivalent product R&D) |
| List length | **Long** |
| Grain | Named **live-here urban patch** + **house suburb** |
| Suburb | **Not a city.** Private houses on the ground (Cherry Hill, Kfar Shmaryahu, moshav-type). Named now, **measured later** |
| Size | Skip places too small for crime rates / SKUs |

## What we measure (v1)

**In:** state take stack A/D/E; forced savings B; grocery SKUs; restaurants; clothes (Nike/Adidas/Zara/H&M/Uniqlo-if-any); rent 1BR/1 bath **per m²**; cars same model new + ~5yr used (sticker includes tax, break out tax); crime neighborhood **and** city; terror/war **attempts and deaths** every country; road deaths **city and country**; tech hours from **real data**; transit/car-needed/nature **stated not scored**.

**Out (v1):** buy housing; forced health premiums; healthcare quality; climate; English; visa; flights to Israel; Jewish life; schools; bureaucracy; employer NI; voluntary extra pension; HOA/va’ad in the tax stack.

## Tax stack (A/B/D/E)

See `methods/tax.md`. Short:

- **A** — income tax + employee NI/SSC + city wage tax. % of $180k.
- **B** — **minimum forced employee savings** into *your* fund. Own bar. 0 is allowed (US).
- **D** — VAT/sales **inside the locked baskets only**. Compute $ from prices×local exemptions, then ÷ 180k.
- **E** — housing tax **the renter pays**. $ then ÷ 180k. Landlord property tax = inside rent, don’t add.
- **State take** = A+D+E. **Off paycheck** = A+B.
- **HOA/va’ad** = housing footnote, not state.
- **Car purchase tax** = car tab, not annual %.
- D and E are $ first because the law isn’t “% of salary”; they still display as ¢/$1 gross.
- **Not** payslip% + headline VAT%. **Not** leftover-after-rent × 18%. **Not** OECD Taxing Wages.
- Pension test: state pool → A; your named account → B.

## Prices vs tax

Headline prices = **till/sticker**. Extra column = tax sitting in that price (that *is* D for basket items). Never add D on top of till prices in a COL chart.

## Baskets

Food, restaurants, clothes: lists in `scope.md`. Same SKU / closest local equivalent.

## Crime / roads (abstraction not written yet — don’t collect except if needed)

Neighborhood **and** city; rates per 100k; include attempts for terror/war. Road deaths: city + country.

## Pilot (this wave)

Prove the tax profile works on **four contrasting places** before other tabs:

1. Tel Aviv (IL national A+B, VAT 18%, arnona E)
2. Seattle (US federal A, WA no PIT, B=0, sales tax, E=0 renter)
3. NYC Manhattan (federal + NY + NYC local, B=0, sales, E=0 renter)
4. London (UK IT+NI, auto-enrol B, VAT with food 0-rated, council tax E)

If the stack is readable and classifications don’t break, we extend. If it doesn’t, we fix the abstraction before crime/rent SKUs.

**Pilot result (2026-08-14):** A/B/E compute on all four; D is rules-only until SKU prices. Do not start other abstractions until this is accepted.
