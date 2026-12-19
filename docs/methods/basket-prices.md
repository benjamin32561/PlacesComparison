# Till-price protocol

D cannot be $ without a till. This is how we collect. Not legal advice.

## What a cell is

One SKU, one city, **till/sticker in local currency** (tax already in the number if the jurisdiction is tax-inclusive).

```
tax_in_price = till × rate/(1+rate)   if prices_tax_inclusive
             = till × rate            otherwise
D_usd = Σ (tax_in_price × qty_year) / FX
D_pct = D_usd / 180000
```

Never add D on top of a till chart. The tax inside the till **is** D.

FX: `data/fx/policy.json` (foreign units per 1 USD). `usd = local / fx[ccy]`.

## Source rank (first that exists)

1. **Named supermarket / brand product page** for that city (or the locked national webshop that delivers there). Store name + URL + product title + date.
2. **Official statistical office item price** for that city or country (CBS, BLS Average Price, ONS, Destatis, INSEE, …). Label `source_class: official_avg`.
3. **Gap.** Leave `till: null`.

Out: Numbeo, Expatistan, Reddit, “typical”.

## Normalization

Locked size in `data/tax/basket.json`. If the shelf pack differs, scale linearly and note (`2L milk / 2`).

**Grade — one cell, one quality. Do not average cheap with fancy.**

Groceries, locked chain:

1. Chain **own-brand standard** (Ja!, Tesco, ICA, Hacendado, Esselunga, Shufersal, Continente, Billa, Coop standard / Prix Garantie, Pirkka, …).
2. If none, the cheapest **non-organic, non-specialty** pack of the locked size.
3. Skip when a standard exists: organic / bio, gourmet / “taste of”, kosher-only, kids, delivery-only, mixed pork+beef mince, whole-leg ≠ thighs, per-piece produce with no mass.

Eggs: medium (M), barn/standard — not XL, not bio. Olive oil: the chain’s ordinary bottle (note if it is EVO). Produce: loose / class 1, priced per kg.

Mainstream shop, not a premium grocer (the owner, 2026-12-18). A grocery line is read at a mainstream supermarket. Whole Foods and similar premium grocers are not the locked chain. In the US the lines come from a Target store inside the place (Target's own store-level prices), or from Wegmans in the New Jersey rows. Where no mainstream price can be read, the cell keeps its older reading and says "kept: no mainstream price readable".

Clothes: exact locked model, **list** price not a sale; outlets and off-price stores do not count. Restaurants: see "Actual prices at actual places" below.

The `product` string on the cell is the receipt. If two cities look far apart, read the titles before treating it as a cost-of-living gap.

Do not mix organic premium with the standard line when a standard exists.

Clothes thresholds (NYC <$110, MA <$175) are applied in **USD till** after FX.

`uniqlo_tee` is optional: skip (contribute 0) if `stores.json` says no Uniqlo.

Same grocery webshop may be reused for cities in one labour market (Gush Dan three; London+Cambridge Tesco; Dublin+Cork; NL two; DE three; CH three; SE two; PL two; PT two; FR two; ES two) **only if** the chain’s own site shows one national/metro price. If the site is store-specific, use the live-here store.

## Restaurants (locked)

**Actual prices at actual places (the owner, 2026-12-18).** These rules replace the 2026-12-10 delivery-app exception, the Starbucks Tall lock and the cappuccino chain fallback.

- **The venue's own menu.** Every restaurant price is read from the venue's own published menu: its website, menu PDF or menu image, its QR table menu (MenuAsk in Israel), or its own ordering page (Toast, Square and Cash App pages count as the venue's own). Delivery platforms are out everywhere, Israel included: Wolt, Uber Eats, Deliveroo, Just Eat, 10bis, DoorDash, Glovo, foodora, Bolt Food, Thuisbezorgd, Lieferando and the like. So are aggregators and menu-copy sites (TripAdvisor, Tabelog, Hot Pepper, speisekarte.de, happymenu); they may only supply venue names to look up.
- **Three ordinary venues.** Each line is the median of three different businesses inside the city, with at most one branch of any chain. The venues are ordinary: not deep-discount (JD Wetherspoon is excluded), not premium, not a tourist destination, and not fast food for pizza or dinner (Pizza Hut and Domino's are out; Vapiano counts for coffee and beer only).
- **Fewer than three venues.** A two-venue median stands. One venue alone may replace a delivery-app price or a gap, but not another venue's reading. Otherwise the older reading stays.
- **The cell is the receipt.** The cell lists its `venues` (name, address, URL, price), and the note gives the venue count and any weak point: an undated card, a price read from a menu image, or a chain-wide menu.
- **Prices as printed.** US and Canadian prices are pre-tax, and the site adds sales tax. Tips are not included anywhere.

| SKU | Lock |
|-----|------|
| `big_mac` | McDonald’s Big Mac, read from McDonald's own site or app for the country. Where only a delivery price existed, the line takes The Economist's Big Mac index (July 2026), the national in-store price, as an estimate: `"price_kind": "in_store_index"`, `"estimate_kind": "containing_unit"`, tagged national. Euro countries without their own index price (Luxembourg, Monaco) take the euro-area index price as an estimate. Otherwise the cell is a named gap (Belgrade: mcdonalds.rs refuses automated reads). |
| `cappuccino` | Regular cappuccino at a café or restaurant, the median of three venues. Sizes are as printed. |
| `pizza_margherita` | Single-size margherita at a sit-down pizzeria or restaurant, the median of three venues. A shop that only sells 16–18″ pies is not used. |
| `beer_bar_05` | Regular draught lager at a pub or bar, the median of three venues, each scaled linearly to 0.5 L (UK pint × 0.5/0.568). A 1 L pitcher price is not halved into a 0.5 L price. |
| `dinner_for_2` | At each of three ordinary sit-down restaurants: **2 × the median main** + 1 still water; the line is the median of the three totals. Not fine dining, not fast food. |

**Dinner without water (the owner, 2026-12-10).** When the restaurant's menu lists no water, its dinner total = 2 × median main, labelled "no water on the menu". Sparkling water is used where only sparkling is listed, as in Oslo's archive row.

**Locked chain unreadable (the owner, 2026-12-10).** In the original 50 cities, when the locked chain in `stores.json` cannot be read and no official average covers the item, the line may come from another named supermarket chain in the same city. The cell carries `"price_kind": "chain_fallback"` and names the chain.

**Cucumbers sold per piece (the owner, 2026-12-10).** Where the only price is per piece and the shop prints no weight, 1 kg = piece price ÷ 0.35 kg. The cell carries `"assumed_weight_kg": 0.35`. A printed per-kg or unit price is always preferred.

**Suburb baskets (the owner, 2026-12-17).** National prices count for a suburb:
- clothes at the brand's national list price, with `read_for` set to the suburb;
- a chain that prints one national price list, but only if that chain has a branch inside the suburb (name the branch).

Store-specific grocery prices and every restaurant line need a shop or venue inside the suburb's own boundary. Where the suburb has none, the cell is a named gap. UNIQLO is `no_store` unless a store is inside the suburb. A suburb never takes the parent city's price.

**Suburb baskets use the nearest city (the owner, 2026-12-17, later the same day; replaces the "inside the suburb" requirement above).** Pricing every suburb on its own is not practical, and the nearest city's prices are close enough. Every basket line of a suburb is taken from its parent city, the nearest city (`parent_id`). The suburb's cell is a reference, `{"inherit": "parent"}` (with `own_search` when the suburb's own search was recorded); the API resolves it when read to the city's current cell, labelled `estimate_kind: "parent_city"` with `copied_from`, so it always shows the city's latest price and read date. A price already read inside the suburb stays. Where the city line is itself a gap, the suburb keeps its own gap. D for a suburb is then computed with the suburb's own tax rules (state and local sales tax, VAT).

**Wider official unit for a city (the owner, 2026-12-17).** Applies to every topic, not only the basket. When the only official figure for a city covers a wider area, it may be stored as an estimate: a French département, the SPVM's island of Montreal, a Eurostat "greater city", Region Hannover, a Greek police directorate, the canton of Basel-Stadt. The cell carries `"estimate": true` and `"estimate_kind": "containing_unit"`, and names the unit and its population. An exact-city figure always wins when one exists.

**A brand's national shop that prices in euros (the owner, 2026-12-17).** If a brand's own online shop for a non-euro country prices only in EUR, and the shelf price in the local currency is not published, the EUR list price counts for that country. Examples are Nike in Hungary and Czechia, and UNIQLO in Poland. The cell keeps `"currency": "EUR"` and says so in the note. D converts it to dollars at the locked rate, like every other line.

**Tax already inside a price in a tax-exclusive country.** Where shelf prices exclude tax but a seller prints tax-inclusive prices (e.g. LCBO and SAQ alcohol in Canada), the cell carries `"price_includes_tax": true`, and D takes the tax out of the price instead of adding it.

## Files

- Locked chains per city: `data/tax/stores.json`
- Prices: the `skus` cells of `data/domains/till.json`
- Tax rules: `data/tax/basket_rules.json` (one rule per jurisdiction, with the places it applies to; `rates` by category, `sku_rates` for a line whose legal rate differs)
- D: computed by the API when read (`api/places_api/values.py`, `Values.year`), from the prices and the rules

## Coverage rule

A place gets a D $ only if every basket line (all except `uniqlo_tee` where its cell's `gap_kind` is `no_store`) has a price and a tax rule. A partial basket has no D: its gap lists the lines that are missing. Do not compute a silent partial and call it D.
