# Research pipeline

This folder holds the tools that turn research-agent output into data cells. It was moved out of a temporary scratchpad
on 2026-12-19.

## Steps

1. **Brief.** An agent gets a brief from `briefs/` (rules, patch format, resource limits) and a task name. It writes one
   patch per place to `patches/<task>/<place>.json`, plus `patches/<task>/REPORT.md`.
2. **Review.** `python review_eat.py <task>` shows each cell beside its current value, with the venue count.
3. **Check.** `python -I verify_quotes.py <task> <empty download dir>` is for agents not yet trusted. It fetches every
   cited page and confirms that the prices in each venue's `quote` appear on it. A page that needs JavaScript is read with
   `node tools/read_page.mjs <url>`.
4. **Filter.** `python filter_eat.py <task>` applies the venue rules:
   - It keeps a cell with at least two venues, or a cell that replaces a delivery-app price or a gap.
   - It drops a single venue that would replace another venue's reading.
   - It drops any cell with a delivery platform among its sources.

   It writes `patches/<task>_f/`.
5. **Apply.** `python apply_agent.py <task>_f --corrections`. It goes through `scripts/fill_cells.py`, which runs the
   checker after each place and rolls the place back if the checker fails.

   Never run two writers at once.
6. **Suburbs.** A suburb with no reading of its own holds `{"inherit": "parent"}`; the API resolves it to its nearest
   city's current cell when read, so nothing needs re-copying after a city changes.

## Browsers

`tools/cdp.mjs` drives headless Chrome, and `tools/read_page.mjs` prints a page's visible text.
- At most three automated browsers run machine-wide, enforced by lock files.
- Profiles, slot locks and screenshots live in `<system temp>/places-cdp`.
- `powershell -NoProfile -File tools/reap.ps1 -Minutes 5` kills leftover automated Chrome. It never touches the user's
  own Chrome.

## Working files

`patches/`, `dl_*` and `scripts_*` are git-ignored. Applied values and their evidence (venues, quotes, sources) are stored
in the cells, and every change is logged to `data/domains/_fill-log.jsonl`.
