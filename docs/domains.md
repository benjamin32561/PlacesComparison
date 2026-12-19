# Domains

Values live in `data/domains/{topic}.json`, keyed by the place id from `data/places.json`. Every place has a key in every file. A cell is `{"value": x, "source": …}` or `{"value": null, "gap": "…"}`. `not_collected` is the gap for a cell nobody has read a source for yet.

| File | Fields | Not this |
|------|--------|----------|
| `tax.json` | `E_usd`: housing levy the renter of the 45 m² class flat pays. Income tax A and forced savings B are not stored: the income law in code computes them at the salary (`docs/methods/tax.md`). | Employer charges. Healthcare. Anything the income law computes. |
| `till.json` | `currency`, and `skus`: one cell per line of `data/tax/basket.json` (the Toronto 44). | Sale prices. Another city's shelf. |
| `rent.json` | `rent_per_m2_month_usd` (required). Optional, as printed: `rent_per_m2_month_{cur}`, `one_bed_month_{cur}`, `rent_month_{cur}` (whole unit; definition in the note). | A metro average stored as the city. One measure converted into another. |
| `crime.json` | `city` and `patch`: homicide, robbery, assault, burglary per 100k. `terror_war`: city/country attempts and deaths. `roads`: city/country deaths per 100k. | Anti-Jewish crime. Theft counted as burglary. A wider police region as the city. |
| `cars.json` | `model`, `new_otr_local`, `tax_on_new_usd`, `used_otr_local` (empty: no listing rule). | A dealer discount. |
| `place-facts.json` | `transit`, `car_needed`, `nature`, `tech_hours_week`. | A score. |
| `flights.json` | `origin_airport`, `dest_airport`, `block_time_minutes`, `stops`, `fare_usd`, `fare_date`, `carrier`. Israel rows: `destination`. | Trips per year. |
| `healthcare.json` | `public_annual_usd`, `other_annual_usd`, `other_kind`. | A hospital ranking. Anything added to tax A. |
| `climate.json` | `station`, `coldest_month_c`, `hottest_month_c`, `precip_mm_year`, `winter_solstice_daylight_hours`, `summer_humidity`. | A weather score. |
| `antisemitism.json` | `police_incidents`, `police_violent`, `police_geo`, `org_name`, `org_incidents`. | Ordinary crime. The terror series. A national count divided down to a city. |

Schools are not collected.

Israel rows are the baseline. They are not destinations.

Suburb rows are places of their own. Where a suburb has no reading of its own, its cell is a reference to its nearest
city's (`{"inherit": "parent"}`); the API shows the city's current value, marked as the nearest city's figure and naming
the city. A gap that is a fact about the suburb (no UNIQLO there, the flight destination for Israeli suburbs) stays a gap.
