# V1 locked — what we compare, where

Restart 2026-08-14. Previous work in `0old/` is untrusted.

> **Changed 2026-12-08.** RelocationResearch was merged into this project. Flights to Tel Aviv, healthcare, climate, and antisemitism are **in scope** now (rules: `docs/methods/`). The place list is no longer the tables below: it is `data/places.json` (177 cities, 106 suburbs; reading order in `docs/places.md`), and US/EU/Israel tech-R&D is no longer the filter (see `docs/move-search.md`). Values live in `data/domains/*.json`. The 50 cities below keep their archive numbers. Schools stay out.

## Care about

| Domain | What |
|--------|------|
| State take | Stack as **% of the salary** (default $180k; see `docs/methods/tax.md`): **A** income-side, **D** VAT/sales on our baskets, **E** renter housing levies. Employer NI out. |
| Forced savings **B** | Legal **minimum** *you* must put in your own pension/fund — own bar, not “state take.” |
| Forced spend | Skipped for now (e.g. US health premiums) |
| Prices | **Till / sticker** (tax inside) + a **tax-in-the-price** breakdown. Never merge tax% + COL into one mega-number. |
| Groceries | Fixed SKU basket (see below) |
| Restaurants | Fixed items (see below) |
| Clothes | Nike, Adidas, Zara, H&M, Uniqlo-if-present |
| Housing | **Rent only** for now. 1BR / 1 bath, **per m²** |
| Cars | **Same model everywhere**, new + ~5-year used. Sticker includes purchase tax/VAT; break out tax |
| Crime | **Neighborhood/area and city**. Rates per 100k. Ordinary crime **and** terror/war **attempts + deaths**, every country |
| Road deaths | **City and country** rates |
| Tech hours | Real data only; gap if none |
| Transit / car-needed / nature | State, don’t score |
| Flights (from 2026-12-08) | To TLV: block time, stops, one dated economy round-trip fare. Not multiplied by trips. `docs/methods/flights.md` |
| Healthcare (from 2026-12-08) | What a single 27-year-old must pay: public bill and the other required bill. **Not** in tax A. `docs/methods/healthcare.md` |
| Climate (from 2026-12-08) | Coldest / hottest month, precipitation, winter daylight, summer humidity. Not scored. `docs/methods/climate.md` |
| Antisemitism (from 2026-12-08) | Police anti-Jewish series plus one named organization's count, never added; not in crime. `docs/methods/antisemitism.md` |

Skip: buy housing, healthcare quality rankings, English, visa, schools, bureaucracy. (Until 2026-12-08 this line also skipped climate, Israel flights, and Jewish life; those are in scope now, as above.)

Israel (Gush Dan) is the baseline. Raw numbers + charts. No winner.

## Price vs tax (don’t double-count)

See `docs/methods/tax.md`. Short version: A/B/D/E are all **¢ per $1 gross**. A and B come from the income law at the salary; D and E are computed in **$ first** (VAT is on prices, arnona is a bill), then ÷ the salary. Till prices stay till prices; don’t add D on top of them.

## Baskets

**Food (year, one person):** milk 1L ×52; eggs 12 ×24; white loaf ×36; chicken breast 1kg ×18; thighs 1kg ×12; beef mince 1kg ×12; salmon 1kg ×6; shrimp 500g ×6; tuna 160g ×24; rice 1kg ×8; pasta 500g ×18; flour 1kg ×4; olive oil 1L ×4; butter 250g ×12; yellow cheese 400g ×12; yogurt 150g ×52; cottage 250g ×24; potatoes/onions 1kg ×18; tomatoes/cucumbers/bananas 1kg ×24; apples 1kg ×18; frozen peas 450g ×12; cereal 500g ×12; peanut butter 350g ×6; sugar 1kg ×4; coffee 250g ×12; orange juice 1L ×12; water 1.5L ×24; beer 6-pack ×24; wine 750ml ×12; chocolate 100g ×24.

**Restaurants (year):** Big Mac ×12; cappuccino ×52 (Starbucks tall if present); pizza margherita casual ×12; beer 0.5L at a bar ×24; mid dinner for 2 ×6.

**Clothes (year):** Nike Air Force 1 '07 ×1; Adidas Samba OG ×0.5 (every two years); Zara straight jeans ×1; Zara basic tee ×2; H&M jeans ×1; Uniqlo U tee ×1 if the city has Uniqlo.

Exact lines: `data/tax/basket.json`. D rates: `data/tax/basket_d_rules.json`. Till prices not collected yet — D ¢ stays empty.

From 2026-12-08 a basket is complete only when all 44 lines (the Toronto SKU set, same ids as `basket.json`) have a till price. The Uniqlo line may instead be a sourced gap with `gap_kind: "no_store"` when the city has no Uniqlo store. D stays null until then.

## Place rules

- **US, EU, Israel only.** Real **tech R&D** cities (Big Tech / equivalent product R&D).
- Long list. Each city has a **live-here urban patch** (crime + rent) **and** a **house suburb** for later.
- **Suburb ≠ city.** Private houses **on the ground** (Cherry Hill, Kfar Shmaryahu, Kfar Yehezkel-*type* moshav/village). Not Givatayim, Hoboken, Bellevue, Espoo, Potsdam, Sant Cugat.
- Skip places too small for crime rates / SKUs.
- Suburbs are **named now, measured later**.

## Places

### Israel — Gush Dan (one labour market; three patches)

| City | Live-here patch | House suburb (later) |
|------|-----------------|----------------------|
| Tel Aviv | Old North / City Center | Savyon, Rishpon |
| Ramat Gan | Bursa / center | Savyon, Neve Monosson |
| Herzliya | Pituach / center | **Kfar Shmaryahu**, Ga’ash, Shefayim |

### United States

| City | Live-here patch | House suburb (later) |
|------|-----------------|----------------------|
| Palo Alto | downtown / College Terrace | Atherton, Portola Valley |
| Mountain View | Castro | Los Altos Hills |
| San Jose | downtown / Japantown | Saratoga, Monte Sereno |
| Seattle | Capitol Hill / Ballard | Mercer Island, Sammamish |
| New York (Manhattan) | Chelsea / UWS | Scarsdale, Short Hills, Tenafly |
| Brooklyn | Williamsburg / Park Slope | Great Neck, Roslyn |
| Boston / Cambridge | Cambridgeport / Back Bay | Wellesley, Lexington |
| Austin | East / downtown-adjacent | Westlake Hills, Lakeway |
| San Diego | downtown / Little Italy | Rancho Santa Fe, Fairbanks Ranch |
| Denver | RiNo / Capitol Hill | Cherry Hills Village, Highlands Ranch |
| Washington DC | Dupont / Navy Yard | McLean, Potomac, Great Falls |
| Pittsburgh | East Liberty / Lawrenceville | Fox Chapel, Upper St. Clair |
| Portland | inner east | Lake Oswego, West Linn |
| Miami | Brickell / downtown | Pinecrest, Palmetto Bay |
| Philadelphia | Center City / University City | **Cherry Hill** |
| Dallas | Uptown | Highland Park, University Park |

### Europe

| City | Live-here patch | House suburb (later) |
|------|-----------------|----------------------|
| London | Islington / Hackney / Zone 1–2 | Virginia Water, Esher, Gerrards Cross |
| Cambridge (UK) | centre | Histon, Great Shelford |
| Dublin | Docklands / Portobello | Malahide, Foxrock, Killiney |
| Cork | centre | Douglas, Carrigaline |
| Amsterdam | Oud-West / De Pijp | Wassenaar, Blaricum, Laren |
| Eindhoven | centre / Strijp | Waalre, Nuenen |
| Paris | 10–11 or 17 | Le Vésinet, Louveciennes, Ville-d’Avray |
| Nice / Sophia Antipolis | Antibes / Nice centre | Valbonne, Mougins, Opio |
| Berlin | Prenzlauer Berg / Mitte | Kleinmachnow, Stahnsdorf |
| Munich | Maxvorstadt / Schwabing | Grünwald, Pullach |
| Stuttgart | centre / west | Gerlingen |
| Zurich | Kreis 4–5 / Seefeld | Zollikon, Küsnacht, Zumikon |
| Geneva | centre / Eaux-Vives | Cologny, Vandoeuvres, Genthod |
| Lausanne | centre / Flon | Lutry, Saint-Sulpice |
| Stockholm | Södermalm / Vasastan | Djursholm, Danderyd |
| Gothenburg | centre | Hovås, Särö |
| Copenhagen | Vesterbro / Nørrebro | Charlottenlund, Vedbæk, Holte |
| Oslo | Grünerløkka / Frogner | Asker, Stabekk / Jar (Bærum houses) |
| Helsinki | Punavuori / Kallio | Kauniainen, Westend |
| Barcelona | Eixample / Gràcia | Valldoreix, Alella |
| Madrid | Salamanca / Malasaña | La Moraleja |
| Lisbon | Parque das Nações / Príncipe Real | Birre, Quinta da Marinha |
| Porto | centre | Gulpilhares, Valadares |
| Warsaw | Mokotów / Śródmieście | Konstancin-Jeziorna |
| Kraków | centre / Zabłocie | Zabierzów, Modlnica |
| Prague | Vinohrady / Karlín | Nebušice, Horoměřice |
| Vienna | 2 / 7 / 8 | Perchtoldsdorf, Hinterbrühl |
| Milan | Porta Nuova / Isola | Basiglio, Arcore |
| Luxembourg City | Kirchberg / centre | Niederanven, Sandweiler |
| Tallinn | Kesklinn / Telliskivi | Viimsi, Pringi |
| Brussels | Ixelles / EU quarter | Lasne, Rhode-Saint-Genèse |

Europe rarely has US-style sprawl; the suburb column is **villa villages / house communes**, not satellite cities.

## Next

Superseded 2026-12-08: open work is listed on the board's **Coverage** tab and in the plan. The paragraph below is the 2026-08 state.

Tax stack accepted. D **rates** are in for all 50 cities (`data/snapshots/d-rules.json`); labeled rate gaps closed. D **dollars** wait on till prices (44 SKUs × 50 cities). Crime / rent / cars still wait.
