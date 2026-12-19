# Redesign, December 2026 (the owner, 2026-12-19)

A step back over the whole project (problem-decomposition). These are the decisions and the order of work.

## The question

"What would my year look like in place X against Tel Aviv, and how sure is each number?"

It has two layers:
- **Evidence:** what was observed, where, when and how.
- **Derivations:** USD conversion, tax inside prices, what is left out of the salary, per-100k rates, a suburb taking its city's value, and the taxes that follow from the salary.

## The flaw being fixed

Derived values are stored as if they were evidence:
- 4,005 suburb copies of their city's value;
- tax amounts stored in USD;
- D stored as cells;
- a second price store for the 50 archive rows.

As a result, every correction needs follow-up writers: re-copy, archive sync, two D scripts, FX rebase. That is also why `scripts/` holds about 175 dated one-off fixes.

## Target pieces

| Piece | Owns | Seam |
|---|---|---|
| Observation | One cell schema: value in its own currency and unit, source, date, method kind, evidence. | One schema module, with the method kinds as a fixed list. |
| Place graph and fallback | Own value, then parent city, then containing unit, then national value. | A resolver at read time: value for a place and measure, plus how it was found. No stored copies. |
| Money | FX, tax rules, paid price, D, what is left. | One engine, used by the API and the snapshots, with golden tests. |
| Income law | Every amount that depends on income by law: income tax A, forced savings B, income-based health, any income-based renter levy E. | A per-country (and sub-national) module behind one function: salary and place in, amounts out. The salary is any USD amount, chosen on the site. |
| Write path | One writer for every cell. | No archive or merged split. |
| Research | Briefs, patch format, filter, quote checker, apply. | A `research/` folder in the repo, not a temporary scratchpad. |

## Decisions (the owner, 2026-12-19)

1. **Suburbs resolve at read time.** The stored copies are deleted. A suburb with no value of its own shows its parent city's current value, labelled with the city.
2. **The archive merges into one store.** `data/till/prices.json` moves into `data/domains/till.json` once, keeping each old value in the cell's history. The archive scripts, the sync step and the archive-only D script are deleted.
3. **Old material is deleted:** `0old/` and the dated one-off scripts. Git history and `_fill-log.jsonl` keep the record.
4. **Money page:** groceries, eating out and clothes spending become three optional parts.
5. **Evidence grade:** a small mark on each value (three venues, two, one, official average, estimate, parent city), and a site-wide switch that treats weak values as gaps.
6. **Data age:** nothing for now.
7. **Income law in code:**
   - **Scope:** everything that depends on income by law (A, B, income-based health, any income-based E).
   - **Salary:** any amount in USD, default $180,000.
   - **Household:** a single earner first; the interface leaves room for households later.
   - **Tax year:** 2026, with rates and brackets in per-year data tables, so a new year is a new table and not new code.
   - **Validation:** the stored, sourced $180k values become golden tests, plus two or three more salaries per country checked against the government's own calculator.
   - **Order:** after the cleanup. The pilot covers Israel, the UK and the US.

## Order of work

1. Move the research tools into `research/`; delete `0old/` and the dated one-off scripts. **Done 2026-12-19:** 180 scripts and `0old/` removed; 10 tools kept (two archive scripts go in step 2); Chrome profiles now live in the system temp folder and are cleaned up (8.8 GB of leaked profiles removed).
2. Merge the archive price store into `till.json`; build one D engine with tests. **Done 2026-12-19,** widened by the owner to every archive snapshot: every cell carries its real source (or says none was recorded); one rules file (`data/tax/basket_rules.json`); D and the VAT-rate measures are computed when read (`Values.year`, `Values.rule_rate`); `vat.json`, the snapshots, `data/till/`, the D and archive scripts and `places_comparison_id` are gone.
3. Resolve suburb values at read time; delete the copies. **Done 2026-12-19:** a suburb with no reading of its own holds `{"inherit": "parent"}` (4,009 references); `api/places_api/cells.py` defines the three kinds of cell and resolves references when read; the re-copy tools are gone.
4. Write the cell schema and method vocabulary; split the checker into errors and advisories. **Done 2026-12-19:** `cells.problems` is the one validator (checker and writer); fixed lists for price, estimate, source and gap kinds, the estimate kinds' words served to the web; `scripts/verify.py` (no `v1`); the writer locks and writes atomically. Versioned names went with it: `docs/v1-*` became `docs/methods/*`, `docs/scope.md` and `docs/decisions.md` (stale status docs deleted).
5. Money page basket parts; evidence-grade badges and filter. **Done 2026-12-19:** every value carries a grade (strong: a named source, an official average or three or more venues; fair: two venues or a publisher's own estimate; weak: any estimate kind or one venue), computed numbers take their weakest input's grade, and a sidebar switch, "Hide weak evidence", turns weak values into gaps on every page (applied once, where the data is assembled). Groceries, eating out and clothes are Money parts, off by default.
6. Income-law engine: pilot Israel, UK and US, then country by country. **Done 2026-12-19:** all 35 countries in `api/places_api/income/`, numbers by tax year in `data/law/`, 239 guard cases (the stored $180k figures and official calculators or examples at other salaries); the salary is a site setting ($1,000 to $10M). Health that is a share of pay is its own layer: 66 places in 15 countries had it inside A and the Money page added it again. The stored salary figures, the research profiles and `data/tax/shared` are deleted, and the checker forbids storing what the law computes. Method: `docs/methods/tax.md`.
