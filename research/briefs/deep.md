# Deep research round (2026-12-17) — no shortcuts

The owner: "do not take shortcuts, not in the research either. take your time and explore deeply."
Earlier rounds left gaps that say "403", "not read", "not retried", "did not attempt", "unreachable", "no schedule page".
In this round a gap is acceptable ONLY when you have shown that no reachable source publishes the figure.

Project (READ ONLY): the PlacesComparison folder (the repository root). Read first: README.md, docs/methods/basket-prices.md
(all rules, including the 2026-12-10 and 2026-12-17 ones), docs/methods/*.md for your topic, docs/gap-work-2026-12.md,
and BRIEF_cells.md in this folder (cell format). Re-read the data/domains/<topic>.json cells you work on NOW.
SP = this folder (PlacesComparison/research).
Write research/patches/{TASK}/{place_id}.json as you go (format: BRIEF_cells.md) and research/patches/{TASK}/REPORT.md.

## Routes you must try before writing a gap (record each one you tried in the gap text)
1. The publisher's own bulk data: official statistics APIs and downloads (Eurostat API, CBS OData, SSB API, Statistics
   Sweden/BRÅ, Danmarks Statistik API, StatCan WDS, INE (PT/ES) API, ISTAT, ONS API and PIPR tables, FBI Crime Data
   Explorer API, BLS API, city open-data portals (CKAN/Socrata/OpenDataSoft), police annual-report PDFs).
2. A REAL BROWSER for anything that answers curl with 403/captcha/empty JS shell:
   `node research/tools/read_page.mjs <url> [waitMs] [--html out.html]` prints the visible text from a real headless Chrome
   (own throwaway profile). `research/tools/cdp.mjs` exports launch() for scripted clicks, typing, store selection and JSON
   reads (see the functions in the file: goto, eval, click, type, key, mouse, shot). Use it for store pages, flight
   searches, statistics portals and PDFs viewers. Do NOT open the user's own Chrome, do not kill any process you did not
   start, never pass a captcha by deception or a third-party solver; if a hard captcha remains, record it and move on.
3. The Internet Archive: `https://web.archive.org/cdx/search/cdx?url=<url>&output=json&limit=-5` then
   `https://web.archive.org/web/<timestamp>id_/<url>`; say the capture date in the note.
4. A second publisher of the same official figure (national ministry vs statistics office vs city report; ODIHR vs
   national police vs community organisation), and the previous or next year if the latest is unpublished (say the year).
5. Web search in the local language with the official term (e.g. "moord en doodslag per gemeente", "bostadsinbrott
   kommun", "taxa de criminalidade município", "huurprijs per m2 gemeente").

## Validation (required for every value you add)
- Cross-check against a second independent source or an earlier year from the same source; say the result in the note
  ("consistent with 2023: 41", "city report prints the same 37"). Flag anything that moves > 50 % year on year.
- Rates: the numerator and denominator must cover the same area and year; print both in the note.
- Money: the row's own currency; FX is applied by the main session.

## Rules that still hold
- A sourced value or a null with a named gap. No value without a source. 0 only when a statute or published table says 0.
- No store outside the row's own place; till lines per the protocol (no organic, list price, locked sizes).
- Do NOT store a wider or narrower area as the row UNLESS your task says containing units are allowed; if allowed, set
  "estimate": true, "estimate_kind": "containing_unit", and name the unit and its population.
- Never overwrite a value; only replace nulls. Corrections to existing values go in REPORT.md under "Corrections"
  with evidence; the main session decides.

Final message: numbered findings, short; list every cell you could not fill with the routes you tried.
