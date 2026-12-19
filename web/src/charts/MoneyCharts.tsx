/**
 * Money at the chosen salary: stacked bars across places, and one place's waterfall against Tel Aviv.
 */

import * as d3 from "d3";

import type { MoneyRow, Place } from "../api/types";
import { Tip } from "../components/ui";
import { BASE, isSpendingPart, type MoneyPartKey } from "../lib/data";
import { fmtAxis, money, short } from "../lib/format";
import { useTip, useWidth } from "./hooks";

export type PartKey = MoneyPartKey;
/** One part of the year's money. A `spending` part is what the household buys (a slice of the basket), not what the law or the flat takes. */
export type Part = { key: PartKey; label: string; color: string; spending?: true };

/** Every part, in stacking order: what the law and the flat take, then the optional spending parts (flagged by `isSpendingPart`). */
export const PARTS: Part[] = ([
  { key: "A", label: "Income tax A", color: "oklch(0.55 0.12 255)" },
  { key: "B", label: "Forced savings B", color: "oklch(0.68 0.09 255)" },
  { key: "health", label: "Health bill", color: "oklch(0.62 0.10 200)" },
  { key: "health_other", label: "Other health", color: "oklch(0.74 0.07 200)" },
  { key: "E", label: "Renter levy E", color: "oklch(0.66 0.10 300)" },
  { key: "D", label: "Basket tax D", color: "oklch(0.72 0.11 80)" },
  { key: "rent", label: "Rent, 45 m² flat", color: "oklch(0.62 0.12 30)" },
  { key: "groceries", label: "Groceries", color: "oklch(0.68 0.11 145)" },
  { key: "eating_out", label: "Eating out", color: "oklch(0.64 0.11 350)" },
  { key: "clothes", label: "Clothes", color: "oklch(0.60 0.04 60)" },
] as Part[]).map((p) => (isSpendingPart(p.key) ? { ...p, spending: true as const } : p));

/** The parts the law and the flat take: the ones the place page's table and waterfall always show. */
export const FIXED_PARTS: Part[] = PARTS.filter((p) => !p.spending);

/** The parts switched off until the visitor switches them on: the spending parts. */
export const DEFAULT_OFF: PartKey[] = PARTS.filter((p) => p.spending).map((p) => p.key);

export const LEFT_COLOR = "oklch(0.93 0.02 155)";

/**
 * One bar per place: what the law and the flat take, and what is left, out of the salary. The axis runs from 0 to the
 * salary with ticks chosen by d3; a place whose parts exceed the salary is cut at the end of the axis.
 *
 * @param props.gross - The salary, USD (the axis end).
 * @param props.rows - Money rows by place id ("left" already counts only the parts shown).
 * @param props.ids - Ordered place ids.
 * @param props.byId - Places.
 * @param props.onPick - Open a place.
 * @param props.parts - The parts to draw, in order (the ones switched on).
 * @returns The stacked-bar SVG.
 */
export function StackedMoney({ gross, rows, ids, byId, onPick, parts = FIXED_PARTS }: { gross: number; rows: Record<string, MoneyRow>; ids: string[]; byId: Record<string, Place>; onPick: (id: string) => void; parts?: Part[] }) {
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const rowH = 22, left = 170, right = 92;
  const H = ids.length * rowH + 30;
  const x = d3.scaleLinear([0, gross], [left, width - right]).clamp(true);
  return (
    <div ref={ref}>
      <svg className="chart" width={width} height={H} role="img" aria-label={`Where ${money(gross, "USD", 0)} goes, by place`}>
        {x.ticks(4).map((t) => (
          <g key={t}>
            <line x1={x(t)} x2={x(t)} y1={0} y2={H - 22} stroke="var(--color-rule)" />
            <text x={x(t)} y={H - 6} textAnchor="middle">{fmtAxis("usd", t)}</text>
          </g>
        ))}
        {ids.map((id, i) => {
          const r = rows[id];
          if (!r) return null;
          let acc = 0;
          const y = 4 + i * rowH;
          return (
            <g key={id} style={{ cursor: "pointer" }} onClick={() => onPick(id)}>
              <text x={left - 8} y={y + 13} textAnchor="end" style={{ fontSize: 12, fill: id === BASE ? "var(--color-home-strong)" : "var(--color-ink)", fontWeight: id === BASE ? 600 : 400 }}>
                {short(byId[id]?.name ?? "")}
              </text>
              {parts.map((p) => {
                const v = r.parts[p.key];
                if (!v) return null;
                const x0 = acc;
                acc += v;
                return (
                  <rect key={p.key} x={x(x0)} y={y + 3} width={Math.max(0, x(acc) - x(x0))} height={rowH - 7} fill={p.color}
                    onMouseMove={(e) => show(e, <><b>{byId[id]?.name}</b><div className="r"><span>{p.label}</span><span>{money(v, "USD", 0)}</span></div></>)} onMouseLeave={hide} />
                );
              })}
              <rect x={x(acc)} y={y + 3} width={Math.max(0, x(gross) - x(acc))} height={rowH - 7} fill={LEFT_COLOR}
                onMouseMove={(e) => show(e, <><b>{byId[id]?.name}</b><div className="r"><span>Left</span><span>{money(r.left, "USD", 0)}</span></div>{r.missing.length > 0 && <div style={{ opacity: 0.8 }}>No value: {r.missing.join(", ")}</div>}</>)} onMouseLeave={hide} />
              <text x={width - right + 8} y={y + 13} style={{ fontSize: 12, fill: "var(--color-ink)", fontWeight: 500 }}>
                {money(r.left, "USD", 0)}
                {r.missing.length > 0 ? " *" : ""}
              </text>
            </g>
          );
        })}
      </svg>
      <Tip tip={tip} />
    </div>
  );
}

/**
 * One place's salary (the rows' `gross`) stepping down to what is left, beside Tel Aviv's. Only the {@link FIXED_PARTS} step down (the
 * spending parts are the Money page's option), so the bar always ends at the row's own `left`.
 *
 * @param props.row - The place's money.
 * @param props.base - Tel Aviv's money.
 * @param props.name - Place name.
 * @returns The waterfall SVG.
 */
export function Waterfall({ row, base, name }: { row: MoneyRow; base: MoneyRow; name: string }) {
  const { ref, width } = useWidth(360);
  const steps = FIXED_PARTS.filter((p) => p.key !== "health_other" || row.parts.health_other || base.parts.health_other);
  const H = 64 + (steps.length + 2) * 30;
  const left = 132, right = 8;
  const x = d3.scaleLinear([0, row.gross], [left, width - right]).clamp(true);
  const lane = (r: MoneyRow, dy: number, color: string) => {
    let at = r.gross;
    return (
      <g>
        <rect x={x(0)} y={20 + dy} width={x(r.gross) - x(0)} height={9} fill={color} opacity={0.9} rx={2} />
        {steps.map((p, i) => {
          const v = r.parts[p.key] ?? 0;
          const x1 = at;
          at -= v;
          return <rect key={p.key} x={x(at)} y={20 + (i + 1) * 30 + dy} width={Math.max(v ? 1.5 : 0, x(x1) - x(at))} height={9} fill={p.color} rx={2} />;
        })}
        <rect x={x(0)} y={20 + (steps.length + 1) * 30 + dy} width={Math.max(0, x(r.left) - x(0))} height={9} fill={color} rx={2} />
      </g>
    );
  };
  return (
    <div ref={ref}>
      <svg className="chart" width={width} height={H} role="img" aria-label={`Where ${money(row.gross, "USD", 0)} goes in ${name} and Tel Aviv`}>
        {["Gross", ...steps.map((s) => s.label), "Left"].map((l, i) => (
          <text key={l} x={left - 8} y={20 + i * 30 + 12} textAnchor="end" style={{ fontSize: 12, fill: "var(--color-ink-2)" }}>{l}</text>
        ))}
        {lane(row, 0, "var(--color-ink)")}
        {lane(base, 11, "var(--color-home)")}
        <g transform={`translate(${left},${H - 14})`} style={{ fontSize: 11.5 }}>
          <rect width={10} height={8} fill="var(--color-ink)" y={-7} rx={2} />
          <text x={14}>{name}</text>
          <rect x={120} width={10} height={8} fill="var(--color-home)" y={-7} rx={2} />
          <text x={134}>Tel Aviv</text>
        </g>
      </svg>
    </div>
  );
}
