---
name: Places
description: 283 places measured from Tel Aviv. A daylight reference instrument. Tel Aviv is home; differences are neutral.
colors:
  bg: "oklch(1 0 0)"
  panel: "oklch(0.975 0.004 250)"
  panel-2: "oklch(0.955 0.006 250)"
  rule: "oklch(0.91 0.006 250)"
  rule-strong: "oklch(0.83 0.010 250)"
  ink: "oklch(0.24 0.020 255)"
  ink-2: "oklch(0.42 0.018 255)"
  ink-3: "oklch(0.52 0.014 255)"
  home: "oklch(0.48 0.150 252)"
  home-strong: "oklch(0.40 0.140 252)"
  home-tint: "oklch(0.955 0.025 250)"
  below: "oklch(0.53 0.095 185)"
  below-tint: "oklch(0.955 0.030 185)"
  above: "oklch(0.50 0.150 350)"
  above-tint: "oklch(0.955 0.030 350)"
  est: "oklch(0.55 0.110 75)"
  est-tint: "oklch(0.96 0.040 85)"
  danger: "oklch(0.53 0.190 27)"
typography:
  display:
    fontFamily: "IBM Plex Sans, system-ui, sans-serif"
    fontSize: "28px"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.015em"
  title:
    fontFamily: "IBM Plex Sans, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 600
    lineHeight: 1.2
  body:
    fontFamily: "IBM Plex Sans, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.45
  label:
    fontFamily: "IBM Plex Sans, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 500
    lineHeight: 1.3
  code:
    fontFamily: "IBM Plex Mono, ui-monospace, monospace"
    fontSize: "12px"
    fontWeight: 400
rounded:
  chip: "4px"
  control: "7px"
  panel: "10px"
  pill: "999px"
spacing:
  sidebar: "236px"
  sheet: "380px"
  bar: "56px"
  row: "32px"
components:
  button:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "32px"
  button-primary:
    backgroundColor: "{colors.home}"
    textColor: "#ffffff"
    rounded: "{rounded.control}"
    height: "32px"
  sidebar:
    backgroundColor: "{colors.panel}"
    width: "{spacing.sidebar}"
  evidence-sheet:
    backgroundColor: "{colors.bg}"
    width: "{spacing.sheet}"
---

## Overview

Places is a daylight reference instrument: you at a desk in long sessions, reading many numbers about 283 places against Tel Aviv and opening the evidence behind them. The surface is pure white with blue-black ink, like a well-printed statistical yearbook. One colour means home: Tel Aviv's Mediterranean blue. It marks the reference tick on every strip, the crosshair, the home row and the selected navigation item. A difference against home is teal (below) or plum (above), always with a sign, and never means better or worse.

Color strategy: Restrained. Tinted neutrals carry the page; blue appears only for home, the primary action, selection and focus. Zone colours are data and appear only as dots and marks, never as text or chrome.

## Colors

- `bg` white is the page and the table. `panel` is the sidebar and toolbars; `panel-2` is pressed segments and quiet fills.
- `ink` (16.4:1 on white) for text and values; `ink-2` (8.4:1) for secondary labels; `ink-3` (5.5:1) for units, counts and hints. Never lighter than `ink-3` for text.
- `rule` for row hairlines; `rule-strong` for header rules, control borders and inputs.
- `home` (6.5:1) for the Tel Aviv tick, the home row's name, the primary button, the selected nav item's icon and the focus ring. `home-tint` is the home row band.
- `below` and `above` are the difference pair, used as chip text on their tints. They are deliberately not red/green: neither is good or bad. A chip always carries `+` or `−`.
- `est` ochre on `est-tint` for the `est` tag: an estimate (nearest city, containing unit, constructed itinerary, assumed size, source-flagged).
- `danger` only for real errors (API offline), never for data.
- Zones (dots, marks only): Israel oklch(0.60 0.11 250), United States oklch(0.58 0.13 35), Canada oklch(0.60 0.13 10), UK & Ireland oklch(0.60 0.12 145), Western Europe oklch(0.56 0.13 295), Nordics & Baltics oklch(0.62 0.09 215), Southern Europe oklch(0.63 0.13 80), Central & Eastern Europe oklch(0.58 0.13 330), Japan oklch(0.50 0.02 250). Each clears 3:1 on white.
- Maps and measure colouring use a diverging ramp from `below` through a neutral grey to `above`, centred on Tel Aviv's value.

## Typography

One family: IBM Plex Sans, with tabular figures (`font-feature-settings: "tnum"`) everywhere. IBM Plex Mono only for codes (airport codes, ISO codes, file paths). A fixed rem scale: 28/600 page titles, 20/600 section titles, 15/500 emphasis, 14/400 body and table cells, 12/500 column headers and labels, 11/400 units under headers. Sentence case everywhere; no uppercase tracked eyebrows. Numbers are right-aligned in tables.

## Layout

The app shell is a 236px sidebar (brand, search, navigation, filters) and the page. The evidence sheet opens as a 380px column on the right of the page and pushes the table rather than covering it. The board is full width, dense (32px rows), with grouped column headers by theme and a sticky header and first column. Pages that read (place, methods) cap prose at 72ch. Below 1100px the sidebar collapses to icons; below 820px the sheet becomes a bottom sheet and the board scrolls horizontally with the place column fixed.

## Elevation and shape

Flat. 1px rules, no drop shadows on cards. The only shadow is on floating popovers (the command palette, menus): 0 8px 24px with ink at 30% alpha, no border-plus-wide-shadow pairing on cards. Radii: 4px chips, 7px controls, 10px panels. Z order: page, sticky headers, sheet, menus, palette, tooltip.

## Components

- **Strip** (the signature): a hairline with a faint tick for every city, a 2.4px blue tick for Tel Aviv and a dark dot with a white ring for the place. Used on the place page, in the board's strip mode, in compare rows and in the evidence sheet. Clipped at the 2nd and 98th percentile; an out-of-range dot sits on the end.
- **Difference chip**: 18px high, 4px radius, `below`/`above` text on its tint, sign first (`−$28.15`). `≈` in `ink-3` on `panel-2` when within 0.5%.
- **est tag**: 15px, ochre on its tint, lowercase "est", with a tooltip naming the kind.
- **Grade mark**: three 2px bars, 4, 6.5 and 9px high, 1px apart, after the value and before the `est` tag; one bar filled in `ink-3` is weak, two fair, three strong, the rest in `rule-strong`. No hue, so it stays quieter than `est`. The tooltip gives the grade and why ("strong: 3 venues", "weak: the nearest city's figure (Boston)"); the evidence sheet says it in words. A gap has no mark; a computed number takes the weakest grade of its inputs. The sidebar switch "Hide weak evidence" (remembered) makes every weak value a gap on every page, with the reason "Hidden: the evidence is weak".
- **Scope tags**: 15px, ink-2 text in a 1px `rule-strong` outline, no fill. `nat` marks one figure for a whole country (the same number for every place there: national VAT, a national hate-crime count, a national webshop price); `shared` (dashed outline) marks the same figure from the same source for several places (a metro rent, a shared airport). The tooltip and the evidence sheet name the country or the places.
- **Salary box** (sidebar, under "Salary", above "Evidence"): a 32px input with a `$` prefix, whole dollars, step 5,000, clamped to $1,000–$10,000,000. It applies on Enter or blur (typing never refetches) and is remembered; a "Reset to $180,000" link shows when it is not the default. Every money figure and chart axis follows it.
- **Differences**: in the measure's own units or as a percentage of Tel Aviv's value (sidebar switch, remembered); temperatures always stay in degrees.
- **Gap**: an em-dash in `ink-3` in tables; on the place page the short reason in `ink-3`. The full reason is in the evidence sheet.
- **Evidence sheet**: place and theme as a crumb, the measure title, the value large (30/500), the difference chip, a strip, then a definition list: source (a link when it is a URL), what, read date, local value and currency with the locked rate, status (measured / estimate kind), note. Actions: open the place, all sources for the measure.
- **Board**: checkbox, zone dot, place name (500) and country (ink-3), then measure cells. Modes in a segmented control: Values, Against Tel Aviv (adds chips), Strips (adds strips under values). Columns chooser by theme. Tel Aviv is pinned as the first row on `home-tint`.
- **Segmented control**: `panel` track, selected segment white with a `rule-strong` ring and ink text. Not blue.
- **Buttons**: 32px, 7px radius, white with `rule-strong` border; primary is `home` fill with white text; icon + verb + object labels ("Compare 3 places").
- **Navigation**: sidebar items 13.5/500 `ink-2`; the current item is white with a `rule` ring and a blue icon.
- **Command palette** (`/`): places, measures and pages in one list.

## Motion

150 to 220 ms, ease-out-quart, only for state: sheet open/close (opacity + 8px translate), row hover, sort change. No entrance choreography. Reduced motion makes all of it instant.

## Do's and Don'ts

Do keep Tel Aviv first and blue everywhere. Do show the sign and words with every difference. Do open the evidence for any value in one click. Do keep tables dense and calm.

Do not use red/green for differences, gradients, glass, hero metrics, card grids, uppercase eyebrows, side-stripe borders, or radii above 10px on panels. Do not colour text with zone colours. Do not animate for decoration.
