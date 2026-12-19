/**
 * Any measure against any other, with presets and log axes.
 */

import { ArrowLeftRight } from "lucide-react";
import { useNavigate, useSearchParams } from "react-router";

import { Scatter } from "../charts/Scatter";
import { ErrorState, Loading, PageHead, Segmented } from "../components/ui";
import { BASE, byTheme, ZONE_COLOR } from "../lib/data";
import { useData } from "../lib/useData";
import { useUi } from "../store/ui";

const PRESETS: [string, string, string][] = [
  ["Rent against income tax", "rent_m2", "A_pct"],
  ["Flight time against fare", "flight", "fare"],
  ["Winter cold against winter light", "coldest", "daylight"],
  ["Homicide against burglary", "homicide", "burglary"],
  ["Rent against a Big Mac", "rent_m2", "sku_big_mac"],
  ["Basket tax against rent", "D_usd", "rent_m2"],
  ["Health bill against income tax", "health_pub", "A_pct"],
  ["Rent against the new car", "rent_m2", "rav4"],
];

/**
 * The relations page.
 *
 * @returns The page.
 */
export default function Relations() {
  const { data, error } = useData();
  const [sp, setSp] = useSearchParams();
  const pins = useUi((s) => s.pins);
  const nav = useNavigate();
  if (error) return <ErrorState error={error} />;
  if (!data) return <Loading />;
  const mx = data.measure[sp.get("x") ?? ""] ?? data.measure.rent_m2;
  const my = data.measure[sp.get("y") ?? ""] ?? data.measure.A_pct;
  const logX = sp.get("lx") === "1", logY = sp.get("ly") === "1";
  /**
   * Update the address with new choices.
   *
   * @param patch - Keys to set; undefined removes.
   */
  const set = (patch: Record<string, string | undefined>) => {
    const next = new URLSearchParams(sp);
    for (const [k, v] of Object.entries(patch)) v === undefined ? next.delete(k) : next.set(k, v);
    setSp(next, { replace: true });
  };
  const options = byTheme(data.meta.measures, data.meta.themes);
  const select = (value: string, on: (v: string) => void, label: string) => (
    <label style={{ display: "flex", flexDirection: "column", gap: 4, fontSize: 12, color: "var(--color-ink-2)" }}>
      {label}
      <select className="input" style={{ minWidth: 260 }} value={value} onChange={(e) => on(e.target.value)}>
        {options.map(([t, ms]) => (
          <optgroup key={t} label={t}>
            {ms.map((m) => <option key={m.id} value={m.id}>{m.label} · {m.unit}</option>)}
          </optgroup>
        ))}
      </select>
    </label>
  );
  return (
    <div className="pagepad">
      <PageHead title={<>{my.label} against {mx.label}</>} lede="Every place with both values is a dot, coloured by zone. The dashed crosshair is Tel Aviv: right of it and above it means more than at home, never better or worse. Hover for the place; click to open it." />
      <div className="toolbar" style={{ alignItems: "flex-end", marginBottom: 12 }}>
        {select(mx.id, (v) => set({ x: v }), "Across")}
        <button type="button" className="btn" title="Swap the axes" aria-label="Swap the axes" onClick={() => set({ x: my.id, y: mx.id, lx: logY ? "1" : undefined, ly: logX ? "1" : undefined })}>
          <ArrowLeftRight size={15} aria-hidden="true" />
        </button>
        {select(my.id, (v) => set({ y: v }), "Up")}
        <Segmented label="Across scale" value={logX ? "log" : "lin"} onChange={(v) => set({ lx: v === "log" ? "1" : undefined })} options={[{ id: "lin", label: "Linear across" }, { id: "log", label: "Log across" }]} />
        <Segmented label="Up scale" value={logY ? "log" : "lin"} onChange={(v) => set({ ly: v === "log" ? "1" : undefined })} options={[{ id: "lin", label: "Linear up" }, { id: "log", label: "Log up" }]} />
      </div>
      <div className="toolbar" style={{ marginBottom: 14, gap: 6 }}>
        {PRESETS.map(([l, a, b]) => (
          <button key={l} type="button" className="chip" onClick={() => set({ x: a, y: b, lx: undefined, ly: undefined })}>{l}</button>
        ))}
      </div>
      <section className="panel panel-pad">
        <Scatter mx={mx} my={my} places={data.visible} values={data.values} logX={logX} logY={logY} labels={[BASE, ...pins]} onPick={(id) => nav(`/place/${id}`)} />
        <div className="legend" style={{ marginTop: 10 }}>
          {data.meta.zones.map((z) => <span key={z}><span className="zdot" style={{ background: ZONE_COLOR[z] }} />{z}</span>)}
          <span><span className="zdot" style={{ background: "var(--color-home)" }} />Tel Aviv</span>
        </div>
      </section>
    </div>
  );
}
