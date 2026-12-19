# Rent abstraction

**Rent only.** 1 bedroom, 1 bathroom, **per m² per month**, live-here urban patch. Suburbs named, not measured.

## The cell

```
rent_per_m2_month_local = monthly_asking_or_official_1BR / floor_m2
rent_per_m2_month_usd   = that / fx
```

Floor area: **net/floor m² of the dwelling**, not including building common parts. If the source is sq ft: × 0.092903.

## Size lock

If the source is “1BR” with no m²: use **45 m²** as the class size (same as Israel arnona 1BR-class) and label `size_class: assumed_45m2`. If the source publishes median 1BR m² for that city, use that instead.

## What “1BR / 1 bath” means

- One bedroom, one bathroom.
- Unfurnished preferred; if the market is typically furnished (UK many flats), take the dominant listing class and label it.
- Not a studio. Not 2BR. Not a room in a flatshare.
- In the **live-here patch**, not the metro average.

## Source rank

1. Official rent statistics at patch grain (city housing authority, CBS, ONS private rental, HUD only if FMR is the official published 1BR for that city — HUD is metro/ZIP; use the ZIP that sits in the patch and label grain).
2. Official city-wide 1BR, with `grain: city` (weaker; still better than a blog).
3. Gap.

Out: Numbeo, HousingAnywhere blog roundups, `0old/`.

Asking vs contract: use what the official series is. Don’t mix.

## E vs rent

Arnona / council tax / NL waste tax stay on the Income tab as **E**. Do not add E into the rent cell. Landlord property tax is already inside rent.

## Files

`data/rent/{place_id}.json` → `data/snapshots/rent.json`.

## Current fill (2026-08-14)

**42/50** priced. Still null, with labeled official gaps: ee-tallinn, dk-copenhagen, pl-krakow, pl-warsaw, nl-amsterdam, nl-eindhoven, it-milan, be-brussels. Do not store WiMRA all-renter means, CBS woonlasten after huurtoeslag, NBP sale PLN/m², DST husleje index, or min–max midpoints.
