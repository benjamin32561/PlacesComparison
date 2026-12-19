# Eating-out round 3 (2026-12-18): common instructions

You are pricing restaurant lines for the owner's PlacesComparison project. The owner, 2026-12-18: "actual prices at actual places".
No delivery apps, no premium examples.

FIRST read the main brief: research/BRIEF_eatout_v2.md. It has the rules, the patch format, the resource limits and the rulings
so far (the "Rulings so far" section). Follow it exactly. This file adds round-3 specifics.

SP = PlacesComparison/research
Project: the PlacesComparison folder (the repository root). Read only, except your own research/patches/<TASK>/, research/dl_<TASK>/ and research/scripts_<TASK>/ folders

## Output
- One patch per city: research/patches/<TASK>/<place_id>.json, written as soon as that city is done.
- research/patches/<TASK>/REPORT.md at the end.
- Helper scripts go in research/scripts_<TASK>/ and downloads in research/dl_<TASK>/. Never delete anything outside those two
  folders and your own patch folder.
- Price ONLY the lines your task lists. The other lines of those cities are already done; do not touch them.
- Re-read each current cell first (data/domains/till.json -> places -> <id> -> skus -> <line>). The "_why" goes on the
  patch entry, next to "domain" and "path", NOT inside "cell". It names the old value and its source.

## Earlier rounds
Read the reports your task names before you start. Do not repeat routes that already failed.

## Finding venues
The web-search tool mostly returns delivery and aggregator pages, so work around it:
- Use your own knowledge of ordinary, well-known local venues: neighbourhood cafés, pizzerias with table service,
  ordinary pubs and bars, casual restaurants. Open their own websites directly; guess or search the domain by the
  venue's name.
- Search by venue name + "menu" to find the venue's own domain. Aggregators may only supply names.
- Menus are often PDFs or images. Read PDF text with pdftotext when the item-price pairs survive. Otherwise render the
  page (research/tools/cdp.mjs: launch, goto, shot), read the screenshot, and say "read from the menu image".
- The venue's own ordering pages on Toast, Square and Cash App count, and so do QR menus on MenuAsk. Mark the host.

## Never
- A delivery platform: Uber Eats, DoorDash, Grubhub, Wolt, Deliveroo, Just Eat, Glovo, foodora, Bolt Food, 10bis,
  Lieferando, Thuisbezorgd, SkipTheDishes, Pyszne, e-food, box, Demae-can and the like.
- An aggregator or menu-copy site as the price source.
- Disguising the client or its user agent, or solving a captcha.
- More than one browser session of your own at a time. Keep each session short (open, read, close). Use only
  research/tools/read_page.mjs or research/tools/cdp.mjs; they enforce the 3-browser cap machine-wide.
- Touching any process you did not start. After each browser batch run
  `powershell -NoProfile -File research/tools/reap.ps1 -Minutes 5`.

## Quality bar
- Three different ordinary businesses per line, at most one branch of any chain. Store their median.
- The three prices should be within about a factor of two of each other.
- A two-venue median is acceptable after real effort.
- One venue alone is used only when the current cell is a delivery-app price or a gap.
- A gap lists the venues and URLs tried and what each returned.

## Evidence (required)
Every price must come from a page or PDF you fetched yourself in this session. In each venue entry, add `"quote"`: the
exact text from that page that shows the item and its price (copied, at most about 150 characters), and `"fetched"`: the
URL you actually fetched. When you read a menu image, write `"quote": "read from the menu image: <what it shows>"` and
keep the screenshot in research/dl_<TASK>/. Never write a price you did not see on the venue's own page. If you are unsure,
leave the line open; an open line is fine, a guessed price is not.

## Summary at the end
Per city: the values and their venues. Then each line left open, with the routes tried.
