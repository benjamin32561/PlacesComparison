# Crime + roads abstraction

Neighborhood **and** city. Rates per 100k residents. No winner. Not a risk score.

## Ordinary crime (four lines)

| Line | What |
|------|------|
| Homicide | Intentional homicide / murder + manslaughter as the publisher defines. Do not mix in traffic deaths. |
| Robbery | Robbery (not theft). |
| Assault | Serious / aggravated assault if that’s what the publisher tables; say which. |
| Burglary | Residential burglary if split; else burglary and note. |

Each line has **two grains**:

- **Patch** = live-here (precinct / borough / quartier / statistischer Gebiet).
- **City** = municipality.

If patch is not published → `patch: null` + gap. **Do not** copy the city rate into the patch cell.

Year: latest complete calendar year the publisher labels. Same year for patch and city when both exist.

Per 100k = count / population × 100000. Use the publisher’s own rate if they print one; else compute from their count + their population and show the arithmetic.

## Terror / war (every country)

Two numbers, **attempts** and **deaths**, latest complete year (or trailing 12 months if that’s what the official series is):

- **City** if the official series is city-grain.
- **Country** always.

Israel: include war/rocket deaths and attempts (alerts are attempts only if the official series says so — don’t invent “attempts” from alert counts unless the publisher does). US/EU: official terrorism series or interior ministry. GTD / Wikipedia / blogs out as the stored number.

## Roads

- City road deaths per 100k (municipality).
- Country road deaths per 100k.

Same year if possible. Source: national stats office / WHO only if the national office cites it and we still prefer the national office.

## Sources in

Police open data, city PD CompStat, Home Office / police.uk, INSEE/SSMSI, BKA, CBS IL police, Eurostat city stats **if** they are the official table.

## Sources out

Numbeo, AreaVibes, NeighborhoodScout paywall blogs, `0old/`.

## Files

`data/crime/{place_id}.json` rolled into `data/snapshots/crime.json`.

## Current fill (2026-08-14)

City H/R/A/B **39/36/35/33 / 50**. Four-line complete **32/50**. Patch **2/50** (do not copy city into patch). Country roads **50/50** Eurostat `sdg_11_40`. City roads **29/50** urb_ctran. Country terror still null for US, CH, NO.
