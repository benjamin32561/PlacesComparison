# Suburb crime (2026-12-17) — read BRIEF_cells.md first (cell format)

Project (READ ONLY): the PlacesComparison folder (the repository root). Data: data/domains/crime.json (re-read now), docs/methods/
and docs/gap-work-2026-12.md (how city crime was done: latest full year, offences ÷ population × 100,000).
SP = PlacesComparison/research.
Write research/patches/{TASK}/{place_id}.json (one per suburb, as you go) + REPORT.md.

Fields: for each of your suburb rows, every NULL cell under city.* (homicide_per_100k, robbery_per_100k, assault_per_100k,
burglary_per_100k) and roads.city_deaths_per_100k. Do not touch patch.* or cells that already have a value.

Goal (the owner): the most valid figure for the suburb itself.
1. The suburb's OWN published figure: its own police department / station / municipality in the official series
   (US: FBI Crime Data Explorer agency data for the suburb's own police ORI, offences ÷ the agency's population;
   UK: police.uk street-level crimes inside the suburb's boundary, 12 months, ÷ ONS population; IE: CSO recorded crime by
   Garda station; IL: Israel Police locality data; FR: SSMSI base communale; NL: CBS/Politie per gemeente; BE: federal
   police per commune; CH: BFS PKS per Gemeinde; SE: BRÅ per kommun; DK: Danmarks Statistik per kommune; NO: SSB per
   kommune; FI: Statistics Finland per municipality; EE: per vald; others: the smallest official unit containing it).
2. If the only official unit is wider than the suburb (e.g. a municipality or district containing it), you may use it:
   say which unit, its population, and set "estimate": true with "estimate_kind": "containing_unit".
3. Validate: check one news article or municipal report on crime in that suburb (or its police unit) and say in the note
   whether it agrees (e.g. "local paper reports 3 burglaries in 2024, consistent"). Rates must use the SAME unit's population.
4. If nothing exists, write a null with a named gap saying what you searched. (The nearest city's figure will then be
   used as an estimate by the main session; do NOT copy it yourself.)
Cell: value (rate per 100k, 2 decimals), source (url), as_of 2026-12-17, read_for = suburb id, year, note (counts,
population, unit, validation). Speed matters: script the bulk sources, do not polish. Never kill browser windows.
Final message: numbered findings, short.
