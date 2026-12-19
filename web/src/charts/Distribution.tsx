/**
 * Distribution charts for one measure: a beeswarm by zone, a histogram, and ranked bars.
 */

import * as d3 from "d3";
import { useMemo } from "react";

import type { Measure, Place, ValueMatrix } from "../api/types";
import { Tip } from "../components/ui";
import { BASE, colorScale, HOME, ZONE_COLOR, type Stats } from "../lib/data";
import { diffOf, fmt, fmtAxis, short } from "../lib/format";
import { useTip, useWidth } from "./hooks";

/** Props shared by the distribution charts. */
interface DistProps {
  m: Measure;
  st: Stats;
  values: ValueMatrix;
  byId: Record<string, Place>;
  zones: string[];
  onPick: (id: string) => void;
  log?: boolean;
  highlight?: string[];
}

/**
 * Tooltip body for one place on one measure.
 *
 * @param p - Place.
 * @param m - Measure.
 * @param v - Value.
 * @param base - Tel Aviv's value.
 * @returns Tooltip content.
 */
export function placeTip(p: Place, m: Measure, v: number, base?: number) {
  const d = p.id === BASE ? null : diffOf(m, v, base);
  return (
    <>
      <b>{p.name}</b> <span style={{ opacity: 0.7 }}>{p.kind === "city" ? p.country : "suburb"}</span>
      <div className="r">
        <span>{m.label}</span>
        <span>{fmt(m.kind, v)}</span>
      </div>
      {d && (
        <div className="r">
          <span>against Tel Aviv</span>
          <span>{d.text}</span>
        </div>
      )}
    </>
  );
}

/**
 * Every place as a dot, one row per zone, the Tel Aviv line across.
 *
 * @param props - See DistProps.
 * @returns The swarm SVG.
 */
export function Swarm({ m, st, byId, zones, onPick, log = false, highlight = [] }: DistProps) {
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const used = zones.filter((z) => st.pts.some((p) => byId[p.id]?.zone === z));
  const rowH = 40, top = 22, left = 196, right = 18;
  const H = top + used.length * rowH + 30;
  const x = useMemo(() => {
    const dom: [number, number] = [st.min, st.max === st.min ? st.min + 1 : st.max];
    return (log && st.min > 0 ? d3.scaleLog(dom, [left, width - right]) : d3.scaleLinear(dom, [left, width - right])).nice();
  }, [st, width, log]);
  const color = colorScale(st);
  const nodes = useMemo(() => {
    const out: { id: string; v: number; cx: number; cy: number }[] = [];
    const r = 4.2;
    for (const [zi, z] of used.entries()) {
      const placed: { cx: number; dy: number }[] = [];
      const cy0 = top + zi * rowH + rowH / 2;
      for (const p of st.pts.filter((q) => byId[q.id]?.zone === z)) {
        const cx = x(p.v);
        let dy = 0;
        let k = 0;
        while (placed.some((q) => Math.hypot(q.cx - cx, q.dy - dy) < r * 2 + 0.5) && k < 40) {
          k++;
          dy = (k % 2 ? 1 : -1) * Math.ceil(k / 2) * r * 1.1;
        }
        dy = Math.max(-(rowH / 2 - 3), Math.min(rowH / 2 - 3, dy));
        placed.push({ cx, dy });
        out.push({ id: p.id, v: p.v, cx, cy: cy0 + dy });
      }
    }
    return out;
  }, [st, used, x, byId]);
  return (
    <div ref={ref}>
      <svg className="chart" width={width} height={H} role="img" aria-label={`${m.label} for every place, by zone`}>
        {used.map((z, i) => (
          <g key={z}>
            <line x1={left} x2={width - right} y1={top + i * rowH + rowH / 2} y2={top + i * rowH + rowH / 2} stroke="var(--color-rule)" />
            <circle cx={8} cy={top + i * rowH + rowH / 2} r={4} fill={ZONE_COLOR[z]} />
            <text x={18} y={top + i * rowH + rowH / 2 + 4} style={{ fill: "var(--color-ink-2)", fontSize: 12 }}>{z}</text>
          </g>
        ))}
        {st.base !== undefined && (
          <g>
            <line className="homeline" x1={x(st.base)} x2={x(st.base)} y1={10} y2={H - 26} />
            <text className="homelabel" x={x(st.base) + 5} y={14}>Tel Aviv {fmt(m.kind, st.base)}</text>
          </g>
        )}
        {nodes.map((n) => (
          <circle
            key={n.id}
            className={`mark${highlight.includes(n.id) ? " hot" : ""}`}
            cx={n.cx}
            cy={n.cy}
            r={n.id === BASE ? 6 : byId[n.id].kind === "city" ? 4.2 : 3}
            fill={n.id === BASE ? HOME : color(n.v)}
            stroke={n.id === BASE ? "#fff" : "oklch(0.24 0.02 255 / 0.35)"}
            strokeWidth={n.id === BASE ? 2 : 0.6}
            onMouseMove={(e) => show(e, placeTip(byId[n.id], m, n.v, st.base))}
            onMouseLeave={hide}
            onClick={() => onPick(n.id)}
          />
        ))}
        <g className="axis" transform={`translate(0,${H - 22})`}>
          {x.ticks(log ? 6 : 8).map((t) => (
            <g key={t} transform={`translate(${x(t)},0)`}>
              <line y2={5} />
              <text y={17} textAnchor="middle">{fmtAxis(m.kind, t)}</text>
            </g>
          ))}
        </g>
      </svg>
      <Tip tip={tip} />
    </div>
  );
}

/**
 * How many places fall in each value band, with Tel Aviv's band marked.
 *
 * @param props - See DistProps (zones and log unused).
 * @returns The histogram SVG.
 */
export function Histogram({ m, st, byId, onPick }: DistProps) {
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const H = 170, left = 34, bottom = 24, top = 18;
  const lo = st.lo, hi = st.hi === st.lo ? st.lo + 1 : st.hi;
  const x = d3.scaleLinear([lo, hi], [left, width - 10]).nice();
  const bins = d3.bin<{ id: string; v: number }, number>().value((d) => Math.min(Math.max(d.v, x.domain()[0]), x.domain()[1])).domain(x.domain() as [number, number]).thresholds(x.ticks(24))(st.pts);
  const y = d3.scaleLinear([0, d3.max(bins, (b) => b.length) ?? 1], [H - bottom, top]).nice();
  const color = colorScale(st);
  return (
    <div ref={ref}>
      <svg className="chart" width={width} height={H} role="img" aria-label={`How ${m.label} is distributed`}>
        <g className="grid">{y.ticks(4).map((t) => <line key={t} x1={left} x2={width - 10} y1={y(t)} y2={y(t)} />)}</g>
        {y.ticks(4).map((t) => <text key={t} x={left - 6} y={y(t) + 4} textAnchor="end">{t}</text>)}
        {bins.map((b, i) => {
          const mid = ((b.x0 ?? 0) + (b.x1 ?? 0)) / 2;
          const hasBase = b.some((d) => d.id === BASE);
          return (
            <rect
              key={i}
              className="mark"
              x={x(b.x0 ?? 0) + 1}
              y={y(b.length)}
              width={Math.max(0, x(b.x1 ?? 0) - x(b.x0 ?? 0) - 2)}
              height={H - bottom - y(b.length)}
              fill={hasBase ? HOME : color(mid)}
              rx={2}
              onMouseMove={(e) =>
                show(e, (
                  <>
                    <b>{fmt(m.kind, b.x0 ?? 0)} – {fmt(m.kind, b.x1 ?? 0)}</b>
                    <div>{b.length} place{b.length === 1 ? "" : "s"}: {b.slice(0, 6).map((d) => byId[d.id].name).join(", ")}{b.length > 6 ? "…" : ""}</div>
                  </>
                ))
              }
              onMouseLeave={hide}
              onClick={() => b[0] && onPick(b[0].id)}
            />
          );
        })}
        {st.base !== undefined && <line className="homeline" x1={x(Math.min(Math.max(st.base, lo), hi))} x2={x(Math.min(Math.max(st.base, lo), hi))} y1={top - 6} y2={H - bottom} />}
        <g className="axis" transform={`translate(0,${H - bottom})`}>
          {x.ticks(8).map((t) => (
            <g key={t} transform={`translate(${x(t)},0)`}>
              <line y2={4} />
              <text y={16} textAnchor="middle">{fmtAxis(m.kind, t)}</text>
            </g>
          ))}
        </g>
      </svg>
      <Tip tip={tip} />
    </div>
  );
}

/**
 * Places as horizontal bars in value order, Tel Aviv highlighted.
 *
 * @param props.m - Measure.
 * @param props.st - Statistics.
 * @param props.byId - Places by id.
 * @param props.ids - Ordered ids to draw.
 * @param props.onPick - Open a place.
 * @param props.color - Optional colour per value.
 * @returns The bar chart SVG.
 */
export function RankedBars({ m, st, byId, ids, onPick, values }: { m: Measure; st: Stats; byId: Record<string, Place>; ids: string[]; onPick: (id: string) => void; values: ValueMatrix }) {
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const rowH = 20, left = 170, right = 86;
  const H = ids.length * rowH + 8;
  const lo = Math.min(0, st.min), hi = Math.max(0, st.max);
  const x = d3.scaleLinear([lo, hi === lo ? lo + 1 : hi], [left, width - right]);
  const color = colorScale(st);
  return (
    <div ref={ref}>
      <svg className="chart" width={width} height={H} role="img" aria-label={`${m.label}, ranked`}>
        {st.base !== undefined && <line className="homeline" x1={x(st.base)} x2={x(st.base)} y1={0} y2={H} />}
        {ids.map((id, i) => {
          const v = values[id]?.[m.id]?.v;
          if (v === undefined) return null;
          const y = 4 + i * rowH;
          return (
            <g key={id} className="mark" onClick={() => onPick(id)} onMouseMove={(e) => show(e, placeTip(byId[id], m, v, st.base))} onMouseLeave={hide} style={{ cursor: "pointer" }}>
              <text x={left - 8} y={y + 13} textAnchor="end" style={{ fill: id === BASE ? "var(--color-home-strong)" : "var(--color-ink)", fontWeight: id === BASE ? 600 : 400, fontSize: 12 }}>
                {short(byId[id].name)}
              </text>
              <rect x={Math.min(x(0), x(v))} y={y + 3} width={Math.max(1.5, Math.abs(x(v) - x(0)))} height={rowH - 7} rx={2} fill={id === BASE ? HOME : color(v)} />
              <text x={Math.max(x(0), x(v)) + 6} y={y + 13} style={{ fontSize: 11.5, fill: "var(--color-ink-2)" }}>{fmt(m.kind, v)}</text>
            </g>
          );
        })}
      </svg>
      <Tip tip={tip} />
    </div>
  );
}
