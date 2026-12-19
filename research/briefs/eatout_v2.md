# Eating-out prices, round 2 (the owner, 2026-12-18): actual prices at actual places

The owner: "I care about the actual price in the actual places. ... Make sure you're using actual prices from actual places. You
can browse the Internet and you can most of the times enter the exact place you want to go eat at so we can see exactly
the prices as they are." They found the earlier numbers too high for the US and too low for Israel: they came from delivery
apps (Uber Eats, Just Eat: marked-up menus), from premium examples, and (Israel, Portugal) from Pizza Hut.

SP = PlacesComparison/research
Project: the PlacesComparison folder (the repository root). Read only, except your own research/patches/<TASK>/, research/dl_<TASK>/ and research/scripts_<TASK>/ folders

## Lines
`cappuccino`, `pizza_margherita`, `beer_bar_05`, `dinner_for_2` (data/tax/basket.json). The Big Mac is done centrally from
The Economist's in-store prices, unless your task names a city for it.

## The rule for every city and line
Three ordinary venues inside the city (for a county or region row: inside that county or region), each with its own
published menu showing the price: the venue's website, its menu page or menu PDF, or the chain's own site showing that
branch's prices. Store the MEDIAN of the three; list all three. Re-read the current cell first
(data/domains/till.json → places → <id> → skus → <line>) so your `_why` can name the old value and where it came from.

- **Ordinary**: places residents use regularly: a neighbourhood café or local café chain; a regular pizzeria with table
  service; an ordinary pub or bar; a casual restaurant. Not fine dining, not hotel bars, not tourist-trap venues on the
  main tourist square, not premium "destination" places, not fast food for pizza or dinner (no Pizza Hut, Domino's, Papa
  John's). When unsure, prefer the cheaper of two candidates of the same kind.
- **Three different businesses** per line (at most one branch of any chain), and not the extremes: not a deep-discount
  chain (e.g. JD Wetherspoon, whose coffee is a refillable hot-drinks deal and whose mains are meal deals with a drink),
  not a premium place. Café = a real café cappuccino; dinner = à la carte mains, not meal deals or set menus.
- **Never a delivery platform**: Uber Eats, DoorDash, Grubhub, Postmates, Seamless, Just Eat, Deliveroo, Wolt, Glovo, Bolt
  Food, foodora, 10bis, Lieferando, Thuisbezorgd, Takeaway, Menulog, SkipTheDishes and the like. Delivery menus are marked up.
- **Not** price aggregators (Numbeo, "menu with price" sites, fastfoodmenuprices), not review sites quoting prices.
- `cappuccino`: the regular (standard or small, about 200–240 ml) cappuccino; if one size only, that one; note the size.
- `pizza_margherita`: the regular individual margherita (not family, large or XL); if one size only, that one; note the
  diameter when printed.
- `beer_bar_05`: the bar's standard draught lager (a mainstream local lager), the regular price (not happy hour),
  scaled linearly to 0.5 L. Note the serving size (US pint 16 oz = 473 ml; UK pint 568 ml; 0.4 l; 0.33 l).
- `dinner_for_2`: per venue, 2 × the median of its main courses (list the mains you took the median of; leave out
  starters, sides, specials for two and set menus) + one still water (bottle size and price). If the menu lists no
  water: 2 × median main, saying "no water on the menu". The line's value is the median of the three venues' totals.
- **Prices as printed.** VAT countries: menu prices include VAT (say so). US and Canada: menu prices exclude sales tax,
  which the site adds; never add tax or tip yourself.
- **Currency**: the city's own (USD, CAD, GBP, EUR, CHF, SEK, DKK, NOK, PLN, CZK, HUF, RON, RSD, MDL, JPY, ILS).
- **Check**: the three prices should be within about a factor of two of each other; replace an outlier venue and say
  why. Give the spread (lowest–highest) in the note.
- Fewer than three readable venues after real effort: the median of two (say so), or one (say so). A gap only when none
  can be read; the gap lists the venues and URLs tried and what each returned.

## Rulings so far (2026-12-18, apply them)
- Counts as the venue's own menu: its site, PDF or menu image; its beer list on Untappd for Business; its QR table menu on MenuAsk (`<venue>.menuask.com`,
  mark `"menu_host": "MenuAsk"` on the venue); its own ordering page on Toast, Square or Cash App (mark the host too).
- Pizza: not a shop that sells only 16–18″ pies (not an individual size). Vapiano, Pizza Hut, Domino's, Papa John's: not
  for pizza or dinner (Vapiano may count for coffee or beer).
- Beer: never halve a 1 L pitcher or jug price; it is a volume deal. A 0.3–0.4 l glass scaled up is fine.
- Not premium: leave out a venue you would call premium, upscale or chef-brand (its median would be dropped).
- `_why` goes on the patch entry, next to "domain" and "path", NOT inside "cell" (the apply tool only reads it there).
- A line already applied with three venues stays as it is; do not redo it.

## Patch format
`research/patches/<TASK>/<place_id>.json`:

```json
{"place": "fr-lyon",
 "cells": [
  {"domain": "till", "path": "skus.cappuccino",
   "_why": "Replaced 2026-12-18 (the owner): actual menu prices at three ordinary venues in the city, median. Old value: EUR 4.20 (Starbucks on Uber Eats, a delivery-app price).",
   "cell": {"value": 3.5, "currency": "EUR", "source": "<menu URL of the median venue>", "url": "<same>",
            "as_of": "2026-12-18", "read_for": "fr-lyon", "price_kind": "venue_median",
            "product": "Median venue: Café X, 12 rue Y, Lyon: cappuccino EUR 3.50",
            "venues": [{"name": "...", "address": "...", "url": "...", "item": "...", "price": 3.2, "size": "...", "menu_date": "..."}],
            "note": "Median of three ordinary venues' own menus: A EUR 3.20, B EUR 3.50, C EUR 4.00 (spread 3.20–4.00). VAT included. Read 2026-12-18."}}
 ]}
```

Write each place's file as soon as it is done. At the end write `research/patches/<TASK>/REPORT.md`: per city the four values, the venues, and anything left open.

## Finding venues
- Search in the local language with menu words: "menu prix" / "carte" (FR), "Speisekarte Preise" (DE), "menu prezzi" /
  "carta" (IT), "carta precios" (ES), "menukaart prijzen" (NL), "meny priser" (SE/NO/DK), "ruokalista hinnat" (FI),
  "menu ceny" (PL/CZ), "étlap árak" (HU), "μενού τιμές" (GR), "メニュー 価格" (JP), "תפריט מחירים" (IL); plus the
  neighbourhood name. Skip every delivery-platform result. A venue's own site is usually linked from its Google or
  TripAdvisor listing text; open the venue's own site, not the listing's menu copy.
- Many venues publish the menu as a PDF or an image. Read PDFs as text when the item–price pairs survive; otherwise
  render the page or PDF in the browser and take a screenshot, then read the prices from the image (you can view PNG
  files). Say "read from the menu image" in the note.

## Resources (the owner's PC was overloaded by browsers earlier today)
- Prefer the web-fetch tool or curl / Python urllib, one request at a time.
- When a menu needs JavaScript or is an image: `node research/tools/read_page.mjs <url> [waitMs]` (visible text) or a short
  script on `research/tools/cdp.mjs` (`launch`, `goto`, `eval`, `shot`) for a screenshot. At most THREE automated browsers run
  machine-wide: `launch()` waits for a free slot by itself; keep each session short (open, read, close). One browser per
  agent at a time. After each batch run `powershell -NoProfile -File research/tools/reap.ps1 -Minutes 5`.
- Never disguise the client or change its user agent to get past a block; never solve a captcha.
- Do not touch any process you did not start.
