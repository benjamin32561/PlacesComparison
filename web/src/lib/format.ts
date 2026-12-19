/**
 * Number formatting for every measure kind, and the neutral difference against Tel Aviv.
 */

import type { Kind, Measure } from "../api/types";

const SYM: Record<string, string> = { USD: "$", EUR: "€", GBP: "£", ILS: "₪", JPY: "¥" };

/**
 * Format a number with fixed decimals and thousands separators.
 *
 * @param v - The number.
 * @param d - Decimal places.
 * @returns The formatted string.
 */
export function nf(v: number, d = 0): string {
  return v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
}

/**
 * Format money in a currency: `$12,345`, `€9.99`, `4,539 NOK`.
 *
 * @param v - Amount.
 * @param cur - ISO currency code; USD by default.
 * @param digits - Decimals; two under 100 (none for JPY and HUF, nor for zero), none otherwise, when omitted.
 * @returns The formatted amount with its sign.
 */
export function money(v: number, cur = "USD", digits?: number): string {
  const c = cur.toUpperCase();
  const d = digits ?? (v !== 0 && Math.abs(v) < 100 && c !== "JPY" && c !== "HUF" ? 2 : 0);
  const s = nf(Math.abs(v), d);
  const sym = SYM[c];
  return (v < 0 ? "−" : "") + (sym ? sym + s : `${s} ${c}`);
}

/**
 * Shorten a label for a chart axis, ending in an ellipsis when cut.
 *
 * @param s - The label.
 * @param n - Most characters kept.
 * @returns The label, at most `n` characters.
 */
export function short(s: string, n = 24): string {
  return s.length > n ? `${s.slice(0, n - 1).trimEnd()}…` : s;
}

/**
 * Minutes as `4h 05m`.
 *
 * @param m - Minutes.
 * @returns The duration.
 */
export function hm(m: number): string {
  const h = Math.floor(m / 60);
  const r = Math.round(m % 60);
  return `${h}h ${String(r).padStart(2, "0")}m`;
}

/**
 * Format a measure value by its kind.
 *
 * @param kind - The measure kind.
 * @param v - The value.
 * @returns Display text.
 */
export function fmt(kind: Kind, v: number): string {
  switch (kind) {
    case "usd":
      return money(v, "USD");
    case "pct":
      return `${nf(v, Math.abs(v) < 10 ? 2 : 1)}%`;
    case "rate":
      return nf(v, Math.abs(v) < 10 ? 2 : 1);
    case "minutes":
      return hm(v);
    case "celsius":
      return `${nf(v, 1)}°`;
    case "hours":
      return `${nf(v, 1)} h`;
    case "mm":
      return nf(v, 0);
    case "int":
    case "count":
      return nf(v, 0);
  }
}

/**
 * Format a measure value briefly, for axes.
 *
 * @param kind - The measure kind.
 * @param v - The value.
 * @returns Short text.
 */
export function fmtAxis(kind: Kind, v: number): string {
  if (kind === "usd" && v === 0) return "$0";
  if (kind === "usd") return Math.abs(v) >= 1000 ? `$${nf(v / 1000, Math.abs(v) >= 10000 ? 0 : 1)}k` : money(v, "USD", Math.abs(v) < 10 ? 1 : 0);
  if (kind === "minutes") return `${nf(v / 60, 0)}h`;
  if (kind === "count" || kind === "int") return Math.abs(v) >= 1000 ? `${nf(v / 1000, 1)}k` : nf(v, 0);
  return fmt(kind, v);
}

/** A difference against Tel Aviv: its direction, and the text with a sign. */
export interface Diff {
  dir: "below" | "above" | "same";
  text: string;
}

/**
 * The difference between a place's value and Tel Aviv's, in the measure's own terms.
 *
 * @param m - The measure.
 * @param v - The place's value.
 * @param base - Tel Aviv's value.
 * @param asPct - Say it as a percentage of Tel Aviv's value (temperatures and a zero base stay in their own units).
 * @returns The difference, or null when either value is missing.
 */
export function diffOf(m: Measure, v: number | undefined, base: number | undefined, asPct = false): Diff | null {
  if (v === undefined || base === undefined) return null;
  const d = v - base;
  if (Math.abs(d) < 1e-9 || (base !== 0 && Math.abs(d / base) < 0.005)) return { dir: "same", text: "≈" };
  if (asPct && base !== 0 && m.kind !== "celsius") {
    const pct = (d / Math.abs(base)) * 100;
    const p = Math.abs(pct);
    return { dir: d > 0 ? "above" : "below", text: `${d > 0 ? "+" : "−"}${p >= 1000 ? `${nf(p / 100 + (d > 0 ? 1 : 0), 0)}×` : `${nf(p, p < 10 ? 1 : 0)}%`}` };
  }
  const a = Math.abs(d);
  let s: string;
  switch (m.kind) {
    case "usd":
      s = money(a, "USD");
      break;
    case "pct":
      s = `${nf(a, 1)} pts`;
      break;
    case "minutes":
      s = hm(a);
      break;
    case "celsius":
      s = `${nf(a, 1)}°`;
      break;
    case "hours":
      s = `${nf(a, 1)} h`;
      break;
    case "rate":
      s = nf(a, a < 10 ? 2 : 1);
      break;
    default:
      s = nf(a, 0);
  }
  return { dir: d > 0 ? "above" : "below", text: `${d > 0 ? "+" : "−"}${s}` };
}

/**
 * A date like `2026-08-14` as `14 Aug 2026`; anything else unchanged.
 *
 * @param s - Date text.
 * @returns Readable date.
 */
export function readableDate(s: string): string {
  const m = /^(\d{4})-(\d{2})(?:-(\d{2}))?$/.exec(s.trim());
  if (!m) return s;
  const mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][Number(m[2]) - 1];
  return m[3] ? `${Number(m[3])} ${mon} ${m[1]}` : `${mon} ${m[1]}`;
}

/**
 * The tax on a basket line in words: `VAT 18% in the price`, `Sales tax 8.875% added at the till`, `No sales tax`.
 *
 * @param t - The line's tax.
 * @returns The phrase.
 */
export function taxText(t: { n: string; r: number; i: boolean }): string {
  const pct = `${String(Number((t.r * 100).toFixed(3)))}%`;
  if (t.r === 0) return t.n === "VAT" ? "VAT 0%" : `No ${t.n.toLowerCase().replace(/^gst.*/, "GST")}`;
  return t.i ? `${t.n} ${pct} in the price` : `${t.n} ${pct} added at the till`;
}
