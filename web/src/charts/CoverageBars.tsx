/**
 * Coverage bars: for each measure, measured values, estimates by kind, and gaps, as one stacked bar.
 */

import * as d3 from "d3";

import type { Coverage, Measure, Meta } from "../api/types";
import { Tip } from "../components/ui";
import { useTip, useWidth } from "./hooks";

const EST_COLOR: Record<string, string> = {
  containing_unit: "oklch(0.66 0.11 252)",
  parent_city: "oklch(0.78 0.07 252)",
  constructed_itinerary: "oklch(0.72 0.10 80)",
  assumed_45m2: "oklch(0.84 0.06 80)",
  assumed_weight: "oklch(0.88 0.05 80)",
  portal_average: "oklch(0.78 0.08 55)",
  mean_rent_over_mean_area: "oklch(0.70 0.09 45)",
};

/** One part of a coverage bar. */
export interface CoverPart {
  key: string;
  label: string;
  color: string;
}

/**
 * The bar's parts in order: measured, each estimate kind the API defines, gaps. A publisher's own estimate flag counts
 * as measured.
 *
 * @param kinds - The estimate kinds from `/api/meta`.
 * @returns The parts, with their legend labels and colours.
 */
export function coverParts(kinds: Meta["estimate_kinds"]): CoverPart[] {
  return [
    { key: "measured", label: "Measured", color: "oklch(0.48 0.15 252)" },
    ...Object.entries(kinds).map(([key, k]) => ({ key, label: k.short, color: EST_COLOR[key] ?? "oklch(0.8 0.06 80)" })),
    { key: "gap", label: "Gap, with a reason", color: "oklch(0.93 0.004 250)" },
  ];
}

/**
 * The bars.
 *
 * @param props.coverage - The coverage payload.
 * @param props.measures - Measures to draw, in order.
 * @param props.parts - The bar's parts (`coverParts`).
 * @param props.total - The number of places a bar is out of.
 * @param props.onPick - Open a measure.
 * @returns The SVG.
 */
export function CoverageBars({ coverage, measures, parts, total, onPick }: { coverage: Coverage; measures: Measure[]; parts: CoverPart[]; total: number; onPick: (id: string) => void }) {
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const left = 200, rowH = 20;
  const H = measures.length * rowH + 8;
  const x = d3.scaleLinear([0, total], [left, width - 50]);
  return (
    <div ref={ref}>
      <svg className="chart" width={width} height={H} role="img" aria-label="Coverage by measure">
        {measures.map((m, i) => {
          const c = coverage.measures[m.id];
          if (!c) return null;
          const tagged = Object.entries(c.estimates).filter(([k]) => k !== "source");
          const est = tagged.reduce((a, [, n]) => a + n, 0);
          const counts: Record<string, number> = { measured: c.values - est, gap: c.gaps, ...Object.fromEntries(tagged) };
          let acc = 0;
          const y = 4 + i * rowH;
          return (
            <g key={m.id} style={{ cursor: "pointer" }} onClick={() => onPick(m.id)}>
              <text x={left - 8} y={y + 12} textAnchor="end" style={{ fontSize: 12, fill: "var(--color-ink)" }}>{m.label}</text>
              {parts.map((p) => {
                const n = counts[p.key] ?? 0;
                if (!n) return null;
                const x0 = acc;
                acc += n;
                return (
                  <rect key={p.key} x={x(x0)} y={y + 3} width={Math.max(0, x(acc) - x(x0) - 0.5)} height={rowH - 7} fill={p.color} rx={1.5}
                    onMouseMove={(e) => show(e, <><b>{m.label}</b><div className="r"><span>{p.label}</span><span>{n} of {total}</span></div></>)} onMouseLeave={hide} />
                );
              })}
              <text x={width - 44} y={y + 12} style={{ fontSize: 11.5, fill: "var(--color-ink-2)" }}>{Math.round((c.values / total) * 100)}%</text>
            </g>
          );
        })}
      </svg>
      <Tip tip={tip} />
    </div>
  );
}
