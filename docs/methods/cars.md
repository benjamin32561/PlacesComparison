# Cars abstraction

**Same model everywhere.** Sticker includes purchase tax/VAT. Tax is broken out **on this tab**, not in annual A/B/D/E.

## Locked model

**Toyota RAV4 Hybrid**, FWD or AWD mid trim:

| Region | Trim lock |
|--------|-----------|
| US | RAV4 Hybrid **XLE** (not LE, not Limited/Woodland) |
| Europe | RAV4 Hybrid **2.5 Luna/Mid/Design** equivalent — the mid hybrid, not GR Sport |
| UK | RAV4 Excel or Design hybrid — **Design** if both exist (mid) |
| Israel | RAV4 Hybrid **Luxury / אסאנש** mid list, not G-Plus |

If Hybrid is not sold: petrol RAV4 mid trim, labeled. If RAV4 not sold: **Toyota Corolla Cross Hybrid** mid, labeled substitute — last resort only.

**Denmark / Norway exception (2026-08-15):** RAV4 and Corolla Cross are not on the official Toyota DK/NO 2026 lists. Locked substitute is **Toyota C-HR+ BEV, mid trim = Active AWD** (not entry Active FWD/2WD, not Executive). Label the cell C-HR+; do not store it as a RAV4.

## Two stickers

1. **New** — official national Toyota MSRP / מחירון including mandatory purchase tax/VAT. Break out:
   - pre-tax
   - VAT / sales / purchase tax
   - other (IL purchase tax, US destination, registration if on the sticker)
   - **OTR / on-the-road** as published
2. **~5-year used** — 2021 model-year RAV4 Hybrid, ~80–100k km / ~50–60k miles, same trim class. Source: official used-car index if it exists (IL Yitzhak Levy is commercial — prefer Toyota certified or national stats). If only dealer listings, **gap** rather than a scraped average from cars.com.

## Tax breakout

`tax_on_new_usd` = OTR_usd − pretax_usd. Show it. Do not fold into D (D is the food/restaurant/clothes basket only) or A.

Registration / annual road tax is a **footnote on this tab**, not A/E.

## Files

`data/cars/{place_id}.json` → `data/snapshots/cars.json`.

## Current fill (2026-08-14)

New OTR **50/50**. **dk-copenhagen** and **no-oslo** are labeled **C-HR+ Active AWD** substitutes (RAV4 / Corolla Cross not sold). Used 2021 all null (no official used index). US trim stays XLE Premium as already stored — do not flip to LE.
