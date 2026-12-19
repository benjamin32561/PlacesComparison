/**
 * Shapes of the read API (`api/places_api`). The server owns the measure catalog;
 * the web app reads it from `/api/meta` and never redefines a measure.
 */

export type Kind = "pct" | "usd" | "rate" | "minutes" | "celsius" | "hours" | "mm" | "count" | "int";

/** One comparable number, as defined in `api/places_api/catalog.py`. */
export interface Measure {
  id: string;
  theme: string;
  label: string;
  unit: string;
  kind: Kind;
  domain: string;
  path: string[];
  description: string;
  money: "none" | "usd" | "local";
  scale: number;
  derive: string | null;
  headline: boolean;
  sku: string | null;
  extra: { qty?: number; group?: string; cat?: string };
}

/** A basket line from `data/tax/basket.json`. */
export interface Sku {
  id: string;
  name: string;
  group: "food" | "restaurant" | "clothes";
  cat: string;
  qty: number;
  unit?: string;
}

/** An allow-listed document. */
export interface DocRef {
  slug: string;
  title: string;
  file: string;
}

/** `/api/meta`. */
export interface Meta {
  base: string;
  /** The default salary, USD; the visitor's own is `?salary=` (see `Data.salary`). */
  gross_usd: number;
  flat_m2: number;
  themes: string[];
  zones: string[];
  measures: Measure[];
  skus: Sku[];
  fx: { as_of: string; rates: Record<string, number | { rate: number }>; source?: string };
  airports: Record<string, { lat: number; lon: number; name: string }>;
  /** Every estimate kind: the sentence for a tag's title and the evidence, and a short legend label. */
  estimate_kinds: Record<string, { text: string; short: string }>;
  built: string;
  domains: Record<string, Record<string, unknown>>;
  docs: DocRef[];
}

/** One row of `/api/places`. */
export interface Place {
  id: string;
  name: string;
  kind: "city" | "suburb";
  role: string | null;
  country: string;
  region: string | null;
  zone: string;
  parent_id: string | null;
  children: string[];
  basis: string | null;
  lat: number | null;
  lon: number | null;
  town: string | null;
  airport: string | null;
}

/** How much to trust a figure: a measured value from a named source, an official average or three or more venues (strong); two venues or a publisher-flagged estimate (fair); any derived estimate or a single venue (weak). */
export type Grade = "strong" | "fair" | "weak";

/** One measure for one place: value, estimate kind, short gap reason, local amount. */
export interface Entry {
  v?: number;
  e?: string;
  /** Evidence grade of the value. Absent on computed measures (basket totals, the basket tax D, tax rates) and on gaps. */
  q?: Grade;
  /** Number of venues behind a venue median (a basket line); absent for other evidence. */
  nv?: number;
  /** A suburb's figure taken from its nearest city: that city's id. */
  f?: string;
  g?: string;
  l?: [number, string];
  /** Scope: the same figure for a whole country, or shared by several places. */
  s?: Scope;
  /** How a derived number was made (counts from rates, rates from counts, basket totals, the basket tax, a tax rate). */
  d?: string;
  /** Basket lines: dollars paid at the till (sales tax added where shelf prices exclude it). */
  p?: number;
  /** Basket lines: the tax on the line. */
  t?: TaxInfo;
}

/** Where a figure applies: one figure for a whole country, or the same figure and source for several places. */
export interface Scope {
  k: "country" | "shared";
  n: number;
  /** Country, for `country`. */
  c?: string;
  /** Other places with the same figure (up to 12), for `shared`. */
  w?: string[];
}

/** The tax on a basket line: name, rate (fraction), whether the shelf price includes it, rule id. */
export interface TaxInfo {
  n: string;
  r: number;
  i: boolean;
  j: string;
}

/** `/api/values`: place id → measure id → entry. */
export type ValueMatrix = Record<string, Record<string, Entry>>;

/** One place's money at the chosen salary (`gross`; the default is `Meta.gross_usd`). */
export interface MoneyRow {
  /** The salary, USD. */
  gross: number;
  /**
   * A year of each part, USD, or null with no value. `groceries`, `eating_out` and `clothes` are the spending parts
   * (that part of the basket at the till); `left` does not subtract them, the page does when they are switched on.
   */
  parts: {
    A: number | null; B: number | null; E: number | null; D: number | null; health: number | null; health_other: number | null; rent: number | null;
    groceries: number | null; eating_out: number | null; clothes: number | null;
  };
  /** Evidence grade of each part that has one; a computed part (the basket parts, D) takes the weakest grade of its inputs. */
  grades: Partial<Record<keyof MoneyRow["parts"], Grade>>;
  /** The gross minus the parts the law and the flat take (not the spending parts). */
  left: number;
  missing: string[];
}

/** `/api/basket`. */
export interface BasketPayload {
  skus: Sku[];
  rows: Record<string, Record<string, Entry>>;
}

/** `/api/coverage`. */
export interface Coverage {
  domains: Record<string, { city: Record<string, number>; suburb: Record<string, number> }>;
  measures: Record<string, { values: number; estimates: Record<string, number>; gaps: number; reasons: [string, string[]][] }>;
  publishers: [string, number][];
}

/** A data cell with provenance. Only `value` is guaranteed. */
export interface Cell {
  value: unknown;
  gap?: string;
  source?: string;
  url?: string;
  note?: string;
  as_of?: string;
  currency?: string;
  local_value?: number;
  [key: string]: unknown;
}

/** `/api/places/{id}`. */
export interface PlaceDetail {
  place: Place;
  domains: Record<string, Record<string, unknown>>;
  money: MoneyRow;
}

/** `/api/docs/{slug}`. */
export interface DocBody extends DocRef {
  markdown: string;
}

/** `/api/health`. */
export interface Health {
  ok: boolean;
  version: string;
  places: number;
  built: string;
}
