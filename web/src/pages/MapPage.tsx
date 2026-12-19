/**
 * The map page: places coloured by a measure, framing presets, routes to Tel Aviv, and a ranked side list.
 */

import { useMemo, useState } from "react";
import { useSearchParams } from "react-router";

import { MAP_VIEWS, MapView } from "../charts/MapView";
import { ErrorState, Loading, PageHead, Segmented } from "../components/ui";
import { BASE, byTheme, colorScale, statsOf } from "../lib/data";
import { fmt } from "../lib/format";
import { useData } from "../lib/useData";
import { useUi } from "../store/ui";

/**
 * The map page.
 *
 * @returns The page.
 */
export default function MapPage() {
  const { data, error } = useData();
  const [sp, setSp] = useSearchParams();
  const open = useUi((s) => s.openEvidence);
  const [routes, setRoutes] = useState(true);
  const focus = sp.get("focus");
  const [view, setView] = useState(focus && data?.byId[focus] ? viewFor(data.byId[focus].zone) : "Atlantic");
  const m = data?.measure[sp.get("m") ?? ""] ?? data?.measure.rent_m2;
  const st = useMemo(() => (data && m ? statsOf(data.values, m, data.visible.map((p) => p.id)) : null), [data, m]);
  if (error) return <ErrorState error={error} />;
  if (!data || !m) return <Loading />;
  const color = st ? colorScale(st) : () => "var(--color-ink-3)";
  const ranked = st ? [...st.pts].reverse() : [];
  return (
    <div className="pagepad" style={{ maxWidth: "none" }}>
      <PageHead
        title="Map"
        lede={<>Every place coloured by <b>{m.label.toLowerCase()}</b> ({m.unit}): teal below Tel Aviv, plum above, white rings for no value. Lines run from each departure airport to Tel Aviv. Drag to pan, scroll to zoom, click a place for its source.</>}
        actions={
          <>
            <select className="input" value={m.id} onChange={(e) => { const n = new URLSearchParams(sp); n.set("m", e.target.value); setSp(n, { replace: true }); }} aria-label="Colour by measure">
              {byTheme(data.meta.measures, data.meta.themes).map(([t, ms]) => (
                <optgroup key={t} label={t}>{ms.map((x) => <option key={x.id} value={x.id}>{x.label}</option>)}</optgroup>
              ))}
            </select>
            <Segmented label="Routes" value={routes ? "on" : "off"} onChange={(v) => setRoutes(v === "on")} options={[{ id: "on", label: "Routes" }, { id: "off", label: "No routes" }]} />
          </>
        }
      />
      <div className="toolbar" style={{ marginBottom: 10, gap: 6 }}>
        {MAP_VIEWS.map((v) => (
          <button key={v} type="button" className="chip" aria-pressed={v === view} onClick={() => setView(v)} style={v === view ? { borderColor: "var(--color-home)", color: "var(--color-home-strong)" } : undefined}>{v}</button>
        ))}
        <span className="spacer" />
        {st && (
          <div style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 12, color: "var(--color-ink-2)" }}>
            {fmt(m.kind, st.lo)}
            <div className="ramp" style={{ width: 180 }} />
            {fmt(m.kind, st.hi)}
            {st.base !== undefined && <span style={{ color: "var(--color-home-strong)" }}>· Tel Aviv {fmt(m.kind, st.base)}</span>}
          </div>
        )}
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 1fr) 280px", gap: 16 }}>
        <MapView m={m} st={st} places={data.visible} values={data.values} meta={data.meta} routes={routes} view={view} onPick={(id) => open({ place: id, measure: m.id })} height={640} />
        <div className="panel" style={{ height: 640, overflowY: "auto", padding: "8px 6px" }}>
          <div className="note" style={{ padding: "4px 8px 6px", margin: 0 }}>{ranked.length} places, highest first</div>
          {ranked.map((r, i) => (
            <button key={r.id} type="button" onClick={() => open({ place: r.id, measure: m.id })}
              style={{ display: "grid", gridTemplateColumns: "26px 12px minmax(0, 1fr) auto", alignItems: "center", gap: 6, width: "100%", border: 0, background: r.id === BASE ? "var(--color-home-tint)" : "none", padding: "4px 8px", borderRadius: 6, cursor: "pointer", fontSize: 12.5, textAlign: "left" }}>
              <span className="muted" style={{ fontSize: 11 }}>{i + 1}</span>
              <span className="zdot" style={{ background: r.id === BASE ? "var(--color-home)" : color(r.v) }} />
              <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }} title={`${data.byId[r.id].name}, ${data.byId[r.id].country}`}>{data.byId[r.id].name}</span>
              <span>{fmt(m.kind, r.v)}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

/**
 * The framing preset that best shows a zone.
 *
 * @param zone - Zone name.
 * @returns A preset name.
 */
function viewFor(zone: string): string {
  if (zone === "Japan") return "Japan";
  if (zone === "United States" || zone === "Canada") return "North America";
  if (zone === "Israel") return "Israel";
  return "Europe";
}
