/**
 * The map: countries (Natural Earth), every place coloured by a measure, flight routes into Tel Aviv. Pan and zoom.
 */

import * as d3 from "d3";
import type { FeatureCollection, Geometry } from "geojson";
import { useEffect, useMemo, useRef, useState } from "react";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";

import type { Measure, Meta, Place, ValueMatrix } from "../api/types";
import { Tip } from "../components/ui";
import { BASE, colorScale, HOME, type Stats } from "../lib/data";
import { fmt } from "../lib/format";
import { useTip, useWidth } from "./hooks";

type World = FeatureCollection<Geometry, { name: string }>;
let worldCache: Promise<World> | null = null;

/**
 * Load the country outlines once (a separate chunk).
 *
 * @returns The countries as GeoJSON.
 */
function loadWorld(): Promise<World> {
  worldCache ??= import("../assets/countries-50m.json").then((mod) => {
    const topo = (mod.default ?? mod) as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>;
    return feature(topo, topo.objects.countries) as unknown as World;
  });
  return worldCache;
}

const VIEWS: Record<string, (p: Place) => boolean> = {
  Atlantic: (p) => p.zone !== "Japan",
  Europe: (p) => /Europe|UK|Nordic/.test(p.zone) || p.zone === "Israel",
  "North America": (p) => p.zone === "United States" || p.zone === "Canada",
  Israel: (p) => p.zone === "Israel",
  Japan: (p) => p.zone === "Japan",
  World: () => true,
};

/**
 * The map.
 *
 * @param props.m - Measure to colour by.
 * @param props.st - Its statistics.
 * @param props.places - Places to draw.
 * @param props.values - Value matrix.
 * @param props.meta - Catalog (airports).
 * @param props.routes - Draw routes to Tel Aviv.
 * @param props.view - Initial framing.
 * @param props.onPick - Open a place.
 * @param props.height - Height in px.
 * @returns The map SVG with zoom buttons.
 */
export function MapView({ m, st, places, values, meta, routes, view, onPick, height = 620 }: { m: Measure; st: Stats | null; places: Place[]; values: ValueMatrix; meta: Meta; routes: boolean; view: string; onPick: (id: string) => void; height?: number }) {
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const [world, setWorld] = useState<World | null>(null);
  const [k, setK] = useState(1);
  const svgRef = useRef<SVGSVGElement>(null);
  const gRef = useRef<SVGGElement>(null);
  const zoomRef = useRef<d3.ZoomBehavior<SVGSVGElement, unknown> | null>(null);
  useEffect(() => {
    let live = true;
    void loadWorld().then((w) => live && setWorld(w));
    return () => {
      live = false;
    };
  }, []);
  const located = places.filter((p) => p.lat !== null && p.lon !== null);
  const proj = useMemo(() => {
    const pr = d3.geoEqualEarth().rotate([-12, 0]);
    const all = located.length ? located : places;
    pr.fitExtent([[20, 20], [width - 20, height - 20]], { type: "MultiPoint", coordinates: all.filter((p) => p.lon !== null).map((p) => [p.lon!, p.lat!]) });
    return pr;
  }, [width, height, located.length]); // eslint-disable-line react-hooks/exhaustive-deps
  const path = useMemo(() => d3.geoPath(proj), [proj]);
  const base = places.find((p) => p.id === BASE);
  const color = st ? colorScale(st) : () => "var(--color-ink-3)";
  const present = new Set(places.map((p) => (p.country === "United States" ? "United States of America" : p.country)));

  useEffect(() => {
    const svg = d3.select(svgRef.current!);
    const zoom = d3
      .zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.8, 60])
      .on("zoom", (ev) => {
        d3.select(gRef.current).attr("transform", ev.transform.toString());
        setK(ev.transform.k);
      });
    zoomRef.current = zoom;
    svg.call(zoom).on("dblclick.zoom", null);
    return () => {
      svg.on(".zoom", null);
    };
  }, []);

  useEffect(() => {
    const sel = places.filter(VIEWS[view] ?? VIEWS.Atlantic).filter((p) => p.lon !== null);
    if (!sel.length || !zoomRef.current) return;
    zoomRef.current.translateExtent(path.bounds({ type: "Sphere" }));
    const xy = sel.map((p) => proj([p.lon!, p.lat!])!);
    const [x0, x1] = d3.extent(xy, (d) => d[0]) as [number, number];
    const [y0, y1] = d3.extent(xy, (d) => d[1]) as [number, number];
    const kk = Math.min(40, 0.85 / Math.max((x1 - x0 || 1) / width, (y1 - y0 || 1) / height));
    const raw = d3.zoomIdentity.translate(width / 2, height / 2).scale(kk).translate(-(x0 + x1) / 2, -(y0 + y1) / 2);
    // zoom.transform does not apply the translate extent by itself; keep the frame inside the world.
    const t = zoomRef.current.constrain()(raw, [[0, 0], [width, height]], zoomRef.current.translateExtent());
    d3.select(svgRef.current!).transition().duration(650).ease(d3.easeCubicOut).call(zoomRef.current.transform, t);
  }, [view, proj, path, width, height]); // eslint-disable-line react-hooks/exhaustive-deps

  const r = (p: Place) => (p.id === BASE ? 6 : p.kind === "city" ? 4.2 : 2.6) * Math.pow(k, 0.45) / k;
  const routeList = useMemo(() => {
    if (!routes || !base?.lon) return [];
    const seen = new Map<string, [number, number]>();
    for (const p of places) {
      if (p.zone === "Israel" || !p.airport) continue;
      const ap = meta.airports[p.airport];
      if (ap && !seen.has(p.airport)) seen.set(p.airport, [ap.lon, ap.lat]);
    }
    return [...seen.entries()];
  }, [routes, places, meta.airports, base]);
  const ordered = [...located].sort((a, b) => Number(a.kind === "city") - Number(b.kind === "city") || Number(a.id === BASE) - Number(b.id === BASE));
  const showLabels = (p: Place) => p.id === BASE || (p.kind === "city" ? k > 3.2 : k > 10);

  return (
    <div ref={ref} style={{ position: "relative" }}>
      <svg ref={svgRef} className="chart" width={width} height={height} style={{ background: "oklch(0.97 0.01 240)", borderRadius: 10, cursor: "grab", display: "block" }} role="img" aria-label={`Map of places coloured by ${m.label}`}>
        <g ref={gRef}>
          <path d={path({ type: "Sphere" }) ?? ""} fill="oklch(0.965 0.012 235)" />
          <path d={path(d3.geoGraticule10()) ?? ""} fill="none" stroke="oklch(0.92 0.01 240)" strokeWidth={0.5 / k} />
          {world?.features.map((f, i) => (
            <path key={i} d={path(f) ?? ""} fill={present.has(f.properties.name) ? "oklch(0.995 0.003 250)" : "oklch(0.985 0.003 250)"} stroke="oklch(0.82 0.01 250)" strokeWidth={0.6 / k} />
          ))}
          {base?.lon !== undefined &&
            routeList.map(([code, from]) => (
              <path key={code} d={path({ type: "LineString", coordinates: [from, [base.lon!, base.lat!]] }) ?? ""} fill="none" stroke={HOME} strokeOpacity={0.22} strokeWidth={1 / k} />
            ))}
          {ordered.map((p) => {
            const v = values[p.id]?.[m.id]?.v;
            const [cx, cy] = proj([p.lon!, p.lat!])!;
            return (
              <circle
                key={p.id}
                cx={cx}
                cy={cy}
                r={r(p)}
                fill={p.id === BASE ? HOME : v === undefined ? "#fff" : color(v)}
                stroke={v === undefined && p.id !== BASE ? "var(--color-ink-3)" : "#fff"}
                strokeWidth={(v === undefined ? 1 : 1.2) / k}
                strokeDasharray={v === undefined && p.id !== BASE ? `${2 / k} ${1.5 / k}` : undefined}
                style={{ cursor: "pointer" }}
                onMouseMove={(e) =>
                  show(e, (
                    <>
                      <b>{p.name}</b> <span style={{ opacity: 0.7 }}>{p.country}</span>
                      <div className="r"><span>{m.label}</span><span>{v === undefined ? "no value" : fmt(m.kind, v)}</span></div>
                    </>
                  ))
                }
                onMouseLeave={hide}
                onClick={() => onPick(p.id)}
              />
            );
          })}
          {ordered.filter(showLabels).map((p) => {
            const [cx, cy] = proj([p.lon!, p.lat!])!;
            return (
              <text key={`t-${p.id}`} x={cx + 7 / k} y={cy + 3.5 / k} style={{ fontSize: 11 / k, fill: p.id === BASE ? "var(--color-home-strong)" : "var(--color-ink)", fontWeight: p.id === BASE ? 600 : 500, paintOrder: "stroke", stroke: "#fff", strokeWidth: 3 / k, pointerEvents: "none" }}>
                {p.name}
              </text>
            );
          })}
        </g>
      </svg>
      <div style={{ position: "absolute", right: 12, bottom: 12, display: "flex", flexDirection: "column", gap: 6 }}>
        <button type="button" className="btn sm" aria-label="Zoom in" onClick={() => zoomRef.current && d3.select(svgRef.current!).transition().duration(250).call(zoomRef.current.scaleBy, 1.8)}>+</button>
        <button type="button" className="btn sm" aria-label="Zoom out" onClick={() => zoomRef.current && d3.select(svgRef.current!).transition().duration(250).call(zoomRef.current.scaleBy, 1 / 1.8)}>−</button>
      </div>
      <Tip tip={tip} />
    </div>
  );
}

export const MAP_VIEWS = Object.keys(VIEWS);
