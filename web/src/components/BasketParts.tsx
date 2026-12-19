/**
 * A place's basket in its parts (groceries, eating out, clothes, the whole basket), a year at the till, against Tel Aviv.
 */

import type { BasketPayload } from "../api/types";
import { BASE } from "../lib/data";
import type { Data } from "../lib/useData";
import { DiffChip, EvidenceValue } from "./marks";

export const BASKET_PARTS = [
  ["basket_food", "Groceries"],
  ["basket_restaurant", "Eating out"],
  ["basket_clothes", "Clothes"],
  ["basket_all", "The whole basket"],
] as const;

/** What each part holds, in a line: it is a fixed basket, not a whole year's spending. */
export const PART_NOTE: Record<string, string> = {
  basket_food: "33 grocery lines, own-brand at a mainstream supermarket",
  basket_restaurant: "12 Big Macs · 52 cappuccinos · 12 pizzas · 24 beers · 6 dinners for two; no tips",
  basket_clothes: "6 items at each brand's list price; no sales or outlets",
  basket_all: "all 44 lines",
};

/**
 * Which tax a place's basket carries, in words: `VAT, already in shelf prices` or `Sales tax, added at the till`.
 *
 * @param basket - The basket payload.
 * @param id - Place id.
 * @returns The phrase, or an empty string without priced lines.
 */
export function basketTaxWords(basket: BasketPayload, id: string): string {
  const lines = Object.values(basket.rows[id] ?? {}).filter((e) => e.t && e.v !== undefined);
  if (!lines.length) return "";
  const names = [...new Set(lines.filter((e) => e.t!.r > 0).map((e) => e.t!.n))];
  const added = lines.filter((e) => !e.t!.i && e.t!.r > 0).length;
  const zero = lines.filter((e) => e.t!.r === 0).length;
  const what = names.length ? names.join(" / ") : "No tax";
  const how = added ? `added at the till on ${added} of ${lines.length} lines` : "already in shelf prices";
  return `${what}, ${how}${zero ? `; ${zero} lines carry none` : ""}`;
}

/**
 * Four cards: each part's yearly total at the till and its difference from Tel Aviv.
 *
 * @param props.data - Base data.
 * @param props.id - Place id.
 * @returns The cards.
 */
export function BasketParts({ data, id }: { data: Data; id: string }) {
  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 8 }}>
      {BASKET_PARTS.map(([mid, title]) => {
        const m = data.measure[mid];
        if (!m) return null;
        return (
          <div key={mid} style={{ border: "1px solid var(--color-rule)", borderRadius: 6, padding: "7px 9px", background: "var(--color-bg)" }}>
            <div className="muted" style={{ fontSize: 11.5 }} title={PART_NOTE[mid]}>{title} a year</div>
            <div style={{ fontSize: 15, fontWeight: 500 }}><EvidenceValue m={m} place={id} entry={data.values[id]?.[mid]} /></div>
            {id !== BASE && <DiffChip m={m} v={data.values[id]?.[mid]?.v} base={data.values[BASE]?.[mid]?.v} />}
            {id !== BASE && data.values[BASE]?.[mid]?.v !== undefined && (
              <div className="note" style={{ margin: "2px 0 0", fontSize: 11 }}>Tel Aviv {Math.round(data.values[BASE][mid].v!).toLocaleString("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 })}</div>
            )}
          </div>
        );
      })}
    </div>
  );
}
