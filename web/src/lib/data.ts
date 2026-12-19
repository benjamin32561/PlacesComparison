/**
 * Derived data helpers: zone colours, statistics, filters, the diverging scale centred on Tel Aviv.
 */

import * as d3 from "d3";

import type { Entry, Measure, MoneyRow, Place, ValueMatrix } from "../api/types";

export const BASE = "il-tel-aviv";

/** Zone colours (DESIGN.md): data marks only, never text. */
export const ZONE_COLOR: Record<string, string> = {
  Israel: "oklch(0.60 0.11 250)",
  "United States": "oklch(0.58 0.13 35)",
  Canada: "oklch(0.60 0.13 10)",
  "UK & Ireland": "oklch(0.60 0.12 145)",
  "Western Europe": "oklch(0.56 0.13 295)",
  "Nordics & Baltics": "oklch(0.62 0.09 215)",
  "Southern Europe": "oklch(0.63 0.13 80)",
  "Central & Eastern Europe": "oklch(0.58 0.13 330)",
  Japan: "oklch(0.50 0.02 250)",
};

export const HOME = "oklch(0.48 0.15 252)";
export const BELOW = "oklch(0.53 0.095 185)";
export const ABOVE = "oklch(0.50 0.15 350)";
const MID = "oklch(0.93 0.004 250)";

/**
 * Read an `oklch(L C H)` colour.
 *
 * @param c - The colour text.
 * @returns Lightness, chroma and hue.
 */
function parseOklch(c: string): [number, number, number] {
  const m = /oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)/.exec(c);
  if (!m) throw new Error(`Not an oklch colour: ${c}`);
  return [Number(m[1]), Number(m[2]), Number(m[3])];
}

/**
 * Mix two `oklch()` colours in OKLCH, the hue taking the short way round. d3's colour parser cannot read oklch.
 *
 * @param a - Colour at t = 0.
 * @param b - Colour at t = 1.
 * @param t - Position, clamped to [0, 1].
 * @returns The mixed colour as `oklch()` text.
 */
export function mixOklch(a: string, b: string, t: number): string {
  const u = Math.max(0, Math.min(1, t));
  const [l1, c1, h1] = parseOklch(a);
  const [l2, c2, h2] = parseOklch(b);
  const dh = ((h2 - h1 + 540) % 360) - 180;
  return `oklch(${(l1 + (l2 - l1) * u).toFixed(4)} ${(c1 + (c2 - c1) * u).toFixed(4)} ${((h1 + dh * u + 360) % 360).toFixed(2)})`;
}

/**
 * True when an entry carries a tagged estimate: any estimate kind except a publisher's own "estimate" flag (`source`),
 * which is shown only in the evidence.
 *
 * @param e - Entry.
 * @returns Whether to show the `est` tag.
 */
export function isTagged(e: Entry | undefined): boolean {
  return !!e?.e && e.e !== "source";
}

/** The gap reason of a value hidden by the "Hide weak evidence" switch. */
export const WEAK_HIDDEN = "Hidden: the evidence is weak (switch off “Hide weak evidence” in the sidebar to show it)";

/**
 * Treat every weak value as a gap: the one place the "Hide weak evidence" switch acts. An entry with `q === "weak"`
 * becomes `{ g: WEAK_HIDDEN }`; every other entry (and every row without a weak entry) is passed through as it is.
 *
 * Computed once per source matrix (cached by identity): the board mounts thousands of components that each call
 * `useData`, and they must share one result instead of each scanning the whole matrix.
 *
 * @param matrix - Place id → measure or basket line id → entry (the value matrix or the basket rows).
 * @returns The same shape, with weak entries replaced by gaps.
 */
export function withoutWeak<T extends Record<string, Record<string, Entry>>>(matrix: T): T {
  const cached = WITHOUT_WEAK.get(matrix);
  if (cached) return cached as T;
  const out: Record<string, Record<string, Entry>> = {};
  for (const [pid, row] of Object.entries(matrix)) {
    const ids = Object.keys(row);
    out[pid] = ids.some((id) => row[id].q === "weak") ? Object.fromEntries(ids.map((id) => [id, row[id].q === "weak" ? { g: WEAK_HIDDEN } : row[id]])) : row;
  }
  WITHOUT_WEAK.set(matrix, out);
  return out as T;
}

/** {@link withoutWeak}'s results, by the matrix they were made from. */
const WITHOUT_WEAK = new WeakMap<object, object>();

/** A part of a money row. */
export type MoneyPartKey = keyof MoneyRow["parts"];

/** The spending parts: slices of the basket a household buys. The API's `left` does not subtract them; every other part it does. */
export const SPENDING_KEYS: readonly MoneyPartKey[] = ["groceries", "eating_out", "clothes"];

/**
 * Whether a money part is a spending part.
 *
 * @param key - The part.
 * @returns True for groceries, eating out and clothes.
 */
export function isSpendingPart(key: MoneyPartKey): boolean {
  return SPENDING_KEYS.includes(key);
}

/**
 * Treat every weak money part as a gap, the money counterpart of {@link withoutWeak}. A part graded weak becomes null;
 * a part that the API's `left` subtracts is added back to `left` and listed as missing (a spending part is handled by
 * the Money page's own `counted`, which lists it when it is switched on).
 *
 * @param rows - Money rows by place id, as the API serves them.
 * @returns The rows with weak parts removed; a row without a weak part is passed through as it is.
 */
export function moneyWithoutWeak(rows: Record<string, MoneyRow>): Record<string, MoneyRow> {
  return Object.fromEntries(
    Object.entries(rows).map(([id, row]) => {
      const weak = (Object.keys(row.grades) as MoneyPartKey[]).filter((k) => row.grades[k] === "weak" && row.parts[k] !== null);
      if (!weak.length) return [id, row];
      const parts = { ...row.parts };
      let left = row.left;
      const missing = [...row.missing];
      for (const k of weak) {
        if (!isSpendingPart(k)) {
          left += parts[k]!;
          missing.push(k);
        }
        parts[k] = null;
      }
      return [id, { ...row, parts, left, missing }];
    }),
  );
}

/** The salary range the API accepts, whole USD. */
export const SALARY_MIN = 1_000;
export const SALARY_MAX = 10_000_000;

/**
 * A typed salary made valid: rounded to whole dollars and kept inside the API's range.
 *
 * @param n - The typed number.
 * @returns The salary to use, or null when the input is not a number.
 */
export function clampSalary(n: number): number | null {
  if (!Number.isFinite(n)) return null;
  return Math.min(SALARY_MAX, Math.max(SALARY_MIN, Math.round(n)));
}

/**
 * The evidence grade in words, for a mark's title and the evidence sheet: the grade, then why (the venue count, the
 * estimate kind with the city a suburb borrowed from, or a plain description of the grade).
 *
 * @param e - The entry.
 * @param kinds - The estimate kinds' sentences (`meta.estimate_kinds`).
 * @param cityName - Name of a place by id, for the city of a suburb's figure.
 * @returns For example `strong: 3 venues` or `weak: the nearest city's figure (Boston)`; undefined without a grade.
 */
export function gradeText(e: Entry | undefined, kinds: Record<string, { text: string }>, cityName: (id: string) => string): string | undefined {
  if (!e?.q) return undefined;
  const parts: string[] = [];
  if (e.nv !== undefined) parts.push(`${e.nv} ${e.nv === 1 ? "venue" : "venues"}`);
  if (e.e === "source") parts.push("the publisher marks it as an estimate");
  else if (e.e) parts.push(`${(kinds[e.e]?.text ?? e.e).replace(/^Estimate: /, "")}${e.f ? ` (${cityName(e.f)})` : ""}`);
  if (!parts.length) parts.push({ strong: "a measured value from a named source", fair: "partly estimated", weak: "an estimate" }[e.q]);
  return `${e.q}: ${parts.join("; ")}`;
}

/** Statistics of one measure over a set of places. */
export interface Stats {
  pts: { id: string; v: number }[];
  n: number;
  min: number;
  max: number;
  median: number;
  lo: number;
  hi: number;
  base: number | undefined;
}

/**
 * Sorted values and quantiles for one measure over the given places.
 *
 * @param values - The value matrix.
 * @param m - The measure.
 * @param ids - Place ids to include.
 * @returns The statistics, or null when no place has a value.
 */
export function statsOf(values: ValueMatrix, m: Measure, ids: string[]): Stats | null {
  const pts: { id: string; v: number }[] = [];
  for (const id of ids) {
    const v = values[id]?.[m.id]?.v;
    if (v !== undefined) pts.push({ id, v });
  }
  if (!pts.length) return null;
  pts.sort((a, b) => a.v - b.v);
  const vs = pts.map((p) => p.v);
  const q = (p: number) => d3.quantileSorted(vs, p) ?? vs[0];
  return { pts, n: pts.length, min: vs[0], max: vs[vs.length - 1], median: q(0.5), lo: q(0.02), hi: q(0.98), base: values[BASE]?.[m.id]?.v };
}

/**
 * A colour scale for a measure: teal below Tel Aviv, plum above, grey at Tel Aviv; clipped at the 2nd/98th percentile.
 *
 * @param st - Statistics of the measure.
 * @returns A function from value to colour.
 */
export function colorScale(st: Stats): (v: number) => string {
  const { lo, hi, base } = st;
  const interp = (t: number) => (t < 0.5 ? mixOklch(BELOW, MID, t * 2) : mixOklch(MID, ABOVE, (t - 0.5) * 2));
  if (base !== undefined && base > lo && base < hi) {
    const s = d3.scaleDiverging([lo, base, hi], interp).clamp(true);
    return (v) => s(v);
  }
  const s = d3.scaleSequential([lo, hi === lo ? lo + 1 : hi], interp).clamp(true);
  return (v) => s(v);
}

/** The board's filter state. */
export interface Filters {
  zones: string[];
  kind: "city" | "suburb" | "all";
  query: string;
}

/**
 * Whether a place passes the filters. Tel Aviv always passes.
 *
 * @param p - The place.
 * @param f - The filters.
 * @returns True when shown.
 */
export function passes(p: Place, f: Filters): boolean {
  if (p.id === BASE) return true;
  if (f.zones.length && !f.zones.includes(p.zone)) return false;
  if (f.kind !== "all" && p.kind !== f.kind) return false;
  if (f.query.trim()) {
    const q = norm(f.query);
    if (!norm(`${p.name} ${p.country} ${p.zone}`).includes(q)) return false;
  }
  return true;
}

/**
 * Lower-case without accents, for search.
 *
 * @param s - Text.
 * @returns Normalised text.
 */
export function norm(s: string): string {
  return s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
}

/**
 * Group measures by theme in the server's theme order.
 *
 * @param measures - The catalog.
 * @param themes - Theme order.
 * @returns `[theme, measures]` pairs, empty themes dropped.
 */
export function byTheme(measures: Measure[], themes: string[]): [string, Measure[]][] {
  return themes.map((t) => [t, measures.filter((m) => m.theme === t)] as [string, Measure[]]).filter(([, ms]) => ms.length > 0);
}
