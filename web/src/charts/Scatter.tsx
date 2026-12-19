/**
 * Any measure against any other: each place a dot coloured by zone, Tel Aviv as the crosshair.
 */

import * as d3 from "d3";
import { useMemo, useRef, useState } from "react";

import type { Measure, Place, ValueMatrix } from "../api/types";
import { Tip } from "../components/ui";
import { BASE, HOME, ZONE_COLOR } from "../lib/data";
import { fmt, fmtAxis } from "../lib/format";
import { useTip, useWidth } from "./hooks";

/**
 * The scatter plot.
 *
 * @param props.mx - Measure across.
 * @param props.my - Measure up.
 * @param props.places - Places to draw.
 * @param props.values - Value matrix.
 * @param props.logX - Logarithmic x axis.
 * @param props.logY - Logarithmic y axis.
 * @param props.labels - Ids to label permanently (Tel Aviv and pins).
 * @param props.onPick - Open a place.
 * @returns The SVG with a nearest-dot tooltip.
 */
export function Scatter({ mx, my, places, values, logX, logY, labels, onPick }: { mx: Measure; my: Measure; places: Place[]; values: ValueMatrix; logX: boolean; logY: boolean; labels: string[]; onPick: (id: string) => void }) {
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const [hot, setHot] = useState<string | null>(null);
  const svg = useRef<SVGSVGElement>(null);
  const H = Math.max(420, Math.min(640, Math.round(width * 0.55)));
  const M = { t: 16, r: 20, b: 48, l: 70 };
  const pts = useMemo(
    () =>
      places
        .map((p) => ({ p, x: values[p.id]?.[mx.id]?.v, y: values[p.id]?.[my.id]?.v }))
        .filter((d): d is { p: Place; x: number; y: number } => d.x !== undefined && d.y !== undefined && (!logX || d.x > 0) && (!logY || d.y > 0)),
    [places, values, mx, my, logX, logY],
  );
  const pad = (e: [number, number]): [number, number] => (e[0] === e[1] ? [e[0] - 1, e[1] + 1] : e);
  const x = (logX ? d3.scaleLog() : d3.scaleLinear()).domain(pad(d3.extent(pts, (d) => d.x) as [number, number])).range([M.l, width - M.r]).nice();
  const y = (logY ? d3.scaleLog() : d3.scaleLinear()).domain(pad(d3.extent(pts, (d) => d.y) as [number, number])).range([H - M.b, M.t]).nice();
  const del = useMemo(() => d3.Delaunay.from(pts, (d) => x(d.x), (d) => y(d.y)), [pts, x, y]);
  const bx = values[BASE]?.[mx.id]?.v, by = values[BASE]?.[my.id]?.v;
  if (pts.length < 2) return <div ref={ref} className="state">Fewer than two places have both values with these filters.</div>;
  const ordered = [...pts].sort((a, b) => Number(a.p.kind === "city") - Number(b.p.kind === "city") || Number(a.p.id === BASE) - Number(b.p.id === BASE));
  const labelled = pts.filter((d) => labels.includes(d.p.id) || d.p.id === hot);
  return (
    <div ref={ref}>
      <div className="note" style={{ marginBottom: 6 }}>{pts.length} places with both values</div>
      <svg
        ref={svg}
        className="chart"
        width={width}
        height={H}
        role="img"
        aria-label={`${my.label} against ${mx.label}`}
        onMouseMove={(e) => {
          const r = svg.current!.getBoundingClientRect();
          const i = del.find(e.clientX - r.left, e.clientY - r.top);
          const d = pts[i];
          if (!d || Math.hypot(x(d.x) - (e.clientX - r.left), y(d.y) - (e.clientY - r.top)) > 36) {
            setHot(null);
            hide();
            return;
          }
          setHot(d.p.id);
          show(e, (
            <>
              <b>{d.p.name}</b> <span style={{ opacity: 0.7 }}>{d.p.country}</span>
              <div className="r"><span>{mx.label}</span><span>{fmt(mx.kind, d.x)}</span></div>
              <div className="r"><span>{my.label}</span><span>{fmt(my.kind, d.y)}</span></div>
            </>
          ));
        }}
        onMouseLeave={() => {
          setHot(null);
          hide();
        }}
        onClick={() => hot && onPick(hot)}
        style={{ cursor: hot ? "pointer" : "crosshair" }}
      >
        <g className="grid">{y.ticks(6).map((t) => <line key={t} x1={M.l} x2={width - M.r} y1={y(t)} y2={y(t)} />)}</g>
        <g className="grid">{x.ticks(8).map((t) => <line key={t} y1={M.t} y2={H - M.b} x1={x(t)} x2={x(t)} />)}</g>
        {x.ticks(8).map((t) => <text key={t} x={x(t)} y={H - M.b + 16} textAnchor="middle">{fmtAxis(mx.kind, t)}</text>)}
        {y.ticks(6).map((t) => <text key={t} x={M.l - 8} y={y(t) + 4} textAnchor="end">{fmtAxis(my.kind, t)}</text>)}
        <text x={width - M.r} y={H - 8} textAnchor="end" style={{ fontWeight: 500, fill: "var(--color-ink-2)" }}>{mx.label} · {mx.unit} →</text>
        <text transform={`translate(14,${M.t}) rotate(-90)`} textAnchor="end" style={{ fontWeight: 500, fill: "var(--color-ink-2)" }}>{my.label} · {my.unit} →</text>
        {bx !== undefined && (!logX || bx > 0) && <line className="homeline" x1={x(bx)} x2={x(bx)} y1={M.t} y2={H - M.b} />}
        {by !== undefined && (!logY || by > 0) && <line className="homeline" x1={M.l} x2={width - M.r} y1={y(by)} y2={y(by)} />}
        {ordered.map((d) => (
          <circle
            key={d.p.id}
            cx={x(d.x)}
            cy={y(d.y)}
            r={d.p.id === BASE ? 7 : d.p.kind === "city" ? 4.6 : 3.3}
            fill={d.p.id === BASE ? HOME : ZONE_COLOR[d.p.zone]}
            fillOpacity={d.p.kind === "city" ? 0.9 : 0.45}
            stroke={d.p.id === hot ? "var(--color-ink)" : "#fff"}
            strokeWidth={d.p.id === hot ? 2 : 1}
          />
        ))}
        {labelled.map((d) => (
          <text key={`l-${d.p.id}`} x={x(d.x) + 9} y={y(d.y) + 4} style={{ fill: "var(--color-ink)", fontWeight: 500, paintOrder: "stroke", stroke: "#fff", strokeWidth: 3 }}>
            {d.p.name}
          </text>
        ))}
      </svg>
      <Tip tip={tip} />
    </div>
  );
}
