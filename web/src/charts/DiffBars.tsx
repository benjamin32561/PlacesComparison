/**
 * Diverging bars: every place's difference from Tel Aviv on one measure, in the measure's units or in percent.
 */

import * as d3 from "d3";

import type { Measure, Place, ValueMatrix } from "../api/types";
import { Tip } from "../components/ui";
import { ABOVE, BASE, BELOW } from "../lib/data";
import { fmt, nf, short } from "../lib/format";
import { useUi } from "../store/ui";
import { useTip, useWidth } from "./hooks";

/**
 * The difference of one value from Tel Aviv's, as a number in the chosen unit.
 *
 * @param v - The place's value.
 * @param base - Tel Aviv's value.
 * @param asPct - Percent of Tel Aviv's value instead of the measure's units.
 * @returns The difference.
 */
function diff(v: number, base: number, asPct: boolean): number {
  return asPct ? ((v - base) / Math.abs(base)) * 100 : v - base;
}

/**
 * The chart.
 *
 * @param props.m - The measure.
 * @param props.values - Every value.
 * @param props.ids - Places to draw (those without a value are left out).
 * @param props.byId - Places.
 * @param props.onPick - Open a place.
 * @param props.maxHeight - Scroll beyond this height.
 * @returns The chart, cheapest (lowest) first.
 */
export function DiffBars({ m, values, ids, byId, onPick, maxHeight = 520 }: { m: Measure; values: ValueMatrix; ids: string[]; byId: Record<string, Place>; onPick: (id: string) => void; maxHeight?: number }) {
  const { ref, width } = useWidth(360, 180);
  const { tip, show, hide } = useTip();
  const asPct = useUi((s) => s.diffAs) === "percent";
  const base = values[BASE]?.[m.id]?.v;
  if (base === undefined) return <p className="note">Tel Aviv has no value here, so there is nothing to compare against.</p>;
  const rows = ids
    .filter((id) => id !== BASE && values[id]?.[m.id]?.v !== undefined)
    .map((id) => ({ id, v: values[id][m.id].v!, d: diff(values[id][m.id].v!, base, asPct) }))
    .sort((a, b) => a.d - b.d);
  if (!rows.length) return <p className="note">No place here has every line priced.</p>;
  const rowH = 16, left = 118, right = 74, top = 18;
  const H = top + rows.length * rowH + 4;
  const lo = Math.min(0, rows[0].d), hi = Math.max(0, rows[rows.length - 1].d);
  const x = d3.scaleLinear([lo, hi === lo ? lo + 1 : hi], [left, width - right]).nice();
  const label = (d: number) => (asPct ? `${d > 0 ? "+" : "−"}${nf(Math.abs(d), Math.abs(d) < 10 ? 1 : 0)}%` : `${d > 0 ? "+" : "−"}${fmt(m.kind, Math.abs(d))}`);
  const zero = x(0);
  const anchor = zero > width - right - 50 ? "end" : zero < left + 50 ? "start" : "middle";
  return (
    <div ref={ref} style={{ maxHeight, overflowY: "auto" }}>
      <svg className="chart" width={width} height={H} role="img" aria-label={`${m.label}: difference from Tel Aviv per place`}>
        <line x1={zero} x2={zero} y1={top - 4} y2={H} stroke="var(--color-home)" strokeWidth={2} />
        <text x={zero} y={11} textAnchor={anchor} style={{ fill: "var(--color-home-strong)", fontSize: 11 }}>Tel Aviv {fmt(m.kind, base)}</text>
        {rows.map((r, i) => {
          const y = top + i * rowH;
          return (
            <g key={r.id} style={{ cursor: "pointer" }} onClick={() => onPick(r.id)}
              onMouseMove={(e) => show(e, <><b>{byId[r.id]?.name}</b><div className="r"><span>{m.label}</span><span>{fmt(m.kind, r.v)}</span></div><div className="r"><span>Tel Aviv</span><span>{fmt(m.kind, base)}</span></div><div className="r"><span>difference</span><span>{label(r.d)}</span></div></>)} onMouseLeave={hide}>
              <text x={left - 6} y={y + 11} textAnchor="end" style={{ fontSize: 11, fill: "var(--color-ink)" }}>{short(byId[r.id]?.name ?? r.id, 18)}</text>
              <rect x={Math.min(zero, x(r.d))} y={y + 2} width={Math.max(1.5, Math.abs(x(r.d) - zero))} height={rowH - 5} rx={2} fill={r.d < 0 ? BELOW : ABOVE} opacity={0.85} />
              <text x={width - 2} y={y + 11} textAnchor="end" style={{ fontSize: 10.5, fill: r.d < 0 ? BELOW : ABOVE, fontWeight: 500 }}>{label(r.d)}</text>
            </g>
          );
        })}
      </svg>
      <Tip tip={tip} />
    </div>
  );
}
