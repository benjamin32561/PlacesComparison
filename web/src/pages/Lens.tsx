/**
 * Your lens: the owner's own weights and preferred directions, giving a private ordering. Never the data's verdict.
 */

import * as d3 from "d3";
import { RotateCcw, Trash2 } from "lucide-react";
import { useMemo, useState } from "react";
import { useNavigate } from "react-router";

import type { Measure } from "../api/types";
import { useTip, useWidth } from "../charts/hooks";
import { ErrorState, Loading, PageHead, Segmented, Tip } from "../components/ui";
import { BASE, byTheme } from "../lib/data";
import { fmt, nf, short } from "../lib/format";
import { useData, type Data } from "../lib/useData";
import { useUi, type LensWeight } from "../store/ui";

const PALETTE = ["oklch(0.55 0.12 255)", "oklch(0.62 0.12 30)", "oklch(0.6 0.11 150)", "oklch(0.58 0.13 300)", "oklch(0.68 0.12 80)", "oklch(0.6 0.1 200)", "oklch(0.58 0.13 340)", "oklch(0.5 0.05 250)", "oklch(0.7 0.09 120)", "oklch(0.64 0.1 240)"];

/** One place's lens result. */
interface LensRow {
  id: string;
  score: number;
  coverage: number;
  parts: { id: string; share: number; pct: number }[];
}

/**
 * Score every place: each weighted measure turns into a percentile rank among the shown places (flipped when lower
 * is preferred), and the place's score is the weighted mean over the measures it has.
 *
 * @param data - Base data.
 * @param lens - Weights.
 * @returns Rows sorted by score, high first.
 */
function score(data: Data, lens: Record<string, LensWeight>): LensRow[] {
  const ids = data.visible.map((p) => p.id);
  const active = Object.entries(lens).filter(([id, w]) => w.weight > 0 && data.measure[id]);
  const total = active.reduce((a, [, w]) => a + w.weight, 0) || 1;
  const pct: Record<string, Record<string, number>> = {};
  for (const [mid, w] of active) {
    const pts = ids.map((id) => ({ id, v: data.values[id]?.[mid]?.v })).filter((p): p is { id: string; v: number } => p.v !== undefined).sort((a, b) => a.v - b.v);
    pct[mid] = {};
    pts.forEach((p, i) => {
      const r = pts.length > 1 ? i / (pts.length - 1) : 0.5;
      pct[mid][p.id] = w.prefer === "higher" ? r : 1 - r;
    });
  }
  return ids
    .map((id) => {
      let have = 0, sum = 0;
      const parts: LensRow["parts"] = [];
      for (const [mid, w] of active) {
        const p = pct[mid][id];
        if (p === undefined) continue;
        have += w.weight;
        sum += w.weight * p;
        parts.push({ id: mid, share: (w.weight * p) / total, pct: p });
      }
      return { id, score: have ? sum / have : 0, coverage: have / total, parts };
    })
    .sort((a, b) => b.score - a.score);
}

/**
 * The lens page.
 *
 * @returns The page.
 */
export default function Lens() {
  const { data, error } = useData();
  const lens = useUi((s) => s.lens);
  const setLens = useUi((s) => s.setLens);
  const resetLens = useUi((s) => s.resetLens);
  const nav = useNavigate();
  const [minCover, setMinCover] = useState<"half" | "all">("half");
  const rows = useMemo(() => (data ? score(data, lens) : []), [data, lens]);
  if (error) return <ErrorState error={error} />;
  if (!data) return <Loading />;
  const active = Object.keys(lens).filter((id) => lens[id].weight > 0 && data.measure[id]);
  const colorOf = (id: string) => PALETTE[active.indexOf(id) % PALETTE.length];
  const shown = rows.filter((r) => (minCover === "all" ? r.coverage > 0.999 : r.coverage >= 0.5));
  const homeRank = shown.findIndex((r) => r.id === BASE) + 1;
  return (
    <div className="pagepad" style={{ maxWidth: "none" }}>
      <PageHead
        title="Your lens"
        lede="Your own weights, your own ordering. Each measure you weight becomes a percentile among the places shown (flipped when you prefer lower), and a place's score is the weighted mean of the measures it has. This is your private lens, not the data's verdict; the rest of the site never ranks places."
        actions={<button type="button" className="btn" onClick={resetLens}><RotateCcw size={15} aria-hidden="true" />Reset to the starting weights</button>}
      />
      <div style={{ display: "grid", gridTemplateColumns: "360px minmax(0, 1fr)", gap: 20, alignItems: "start" }}>
        <section className="panel panel-pad" style={{ position: "sticky", top: 12 }}>
          <h3 className="sub">Weights</h3>
          <p className="note">0 leaves a measure out. Pick which way you prefer it.</p>
          {active.map((id) => <WeightRow key={id} m={data.measure[id]} w={lens[id]} color={colorOf(id)} onChange={(w) => setLens(id, w)} />)}
          <label style={{ display: "block", marginTop: 14, fontSize: 12, color: "var(--color-ink-2)" }}>
            Add a measure
            <select className="input" style={{ width: "100%", marginTop: 4 }} value="" onChange={(e) => e.target.value && setLens(e.target.value, { weight: 2, prefer: "lower" })}>
              <option value="">Choose…</option>
              {byTheme(data.meta.measures.filter((m) => !active.includes(m.id)), data.meta.themes).map(([t, ms]) => (
                <optgroup key={t} label={t}>{ms.map((m) => <option key={m.id} value={m.id}>{m.label}</option>)}</optgroup>
              ))}
            </select>
          </label>
        </section>
        <section className="panel panel-pad">
          <div className="toolbar" style={{ marginBottom: 8 }}>
            <h3 className="sub">Places through your lens</h3>
            <span className="note" style={{ margin: 0 }}>{shown.length} places{homeRank ? `; Tel Aviv is ${homeRank}` : ""}</span>
            <span className="spacer" />
            <Segmented label="Coverage" value={minCover} onChange={setMinCover} options={[{ id: "half", label: "At least half the weight known" }, { id: "all", label: "Every weighted measure known" }]} />
          </div>
          <div className="legend" style={{ marginBottom: 8 }}>
            {active.map((id) => <span key={id}><i style={{ width: 10, height: 10, borderRadius: 2, background: colorOf(id), display: "inline-block" }} />{data.measure[id].label}</span>)}
          </div>
          <LensBars rows={shown} data={data} colorOf={colorOf} onPick={(id) => nav(`/place/${id}`)} />
        </section>
      </div>
    </div>
  );
}

/**
 * One weight control.
 *
 * @param props.m - Measure.
 * @param props.w - Its weight.
 * @param props.color - Its colour in the bars.
 * @param props.onChange - New weight, or null to remove.
 * @returns The control row.
 */
function WeightRow({ m, w, color, onChange }: { m: Measure; w: LensWeight; color: string; onChange: (w: LensWeight | null) => void }) {
  return (
    <div style={{ borderTop: "1px solid var(--color-rule)", padding: "10px 0" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        <i style={{ width: 10, height: 10, borderRadius: 2, background: color, display: "inline-block" }} />
        <b style={{ fontWeight: 500, fontSize: 13.5 }}>{m.label}</b>
        <span className="spacer" style={{ flex: 1 }} />
        <button type="button" className="btn quiet sm" onClick={() => onChange(null)} aria-label={`Remove ${m.label}`}><Trash2 size={13} /></button>
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 6 }}>
        <input type="range" min={0} max={5} step={1} value={w.weight} onChange={(e) => onChange({ ...w, weight: Number(e.target.value) })} aria-label={`Weight of ${m.label}`} style={{ flex: 1, accentColor: "var(--color-home)" }} />
        <span style={{ width: 14, textAlign: "right", fontSize: 13 }}>{w.weight}</span>
        <Segmented label={`Preferred direction for ${m.label}`} value={w.prefer} onChange={(prefer) => onChange({ ...w, prefer })} options={[{ id: "lower", label: "Lower" }, { id: "higher", label: "Higher" }]} />
      </div>
    </div>
  );
}

/**
 * Stacked contribution bars: each measure's share of the score.
 *
 * @param props.rows - Lens rows in order.
 * @param props.data - Base data.
 * @param props.colorOf - Colour per measure.
 * @param props.onPick - Open a place.
 * @returns The chart.
 */
function LensBars({ rows, data, colorOf, onPick }: { rows: LensRow[]; data: Data; colorOf: (id: string) => string; onPick: (id: string) => void }) {
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const rowH = 19, left = 200, H = rows.length * rowH + 8;
  const x = d3.scaleLinear([0, 1], [left, width - 90]);
  return (
    <div ref={ref}>
      <svg className="chart" width={width} height={H} role="img" aria-label="Places ordered by your lens">
        {rows.map((r, i) => {
          let acc = 0;
          const y = 4 + i * rowH;
          return (
            <g key={r.id} style={{ cursor: "pointer" }} onClick={() => onPick(r.id)}>
              <text x={left - 8} y={y + 12} textAnchor="end" style={{ fontSize: 12, fill: r.id === BASE ? "var(--color-home-strong)" : "var(--color-ink)", fontWeight: r.id === BASE ? 600 : 400 }}>{i + 1}. {short(data.byId[r.id].name)}</text>
              {r.parts.map((p) => {
                const x0 = acc;
                acc += p.share;
                const v = data.values[r.id]?.[p.id]?.v;
                return <rect key={p.id} x={x(x0)} y={y + 3} width={Math.max(0, x(acc) - x(x0))} height={rowH - 6} fill={colorOf(p.id)} opacity={r.id === BASE ? 1 : 0.85}
                  onMouseMove={(e) => show(e, <><b>{data.byId[r.id].name}</b><div className="r"><span>{data.measure[p.id].label}</span><span>{v === undefined ? "" : fmt(data.measure[p.id].kind, v)}</span></div><div className="r"><span>percentile in your direction</span><span>{nf(p.pct * 100, 0)}</span></div></>)} onMouseLeave={hide} />;
              })}
              <text x={x(acc) + 6} y={y + 12} style={{ fontSize: 11.5, fill: "var(--color-ink-2)" }}>{nf(r.score * 100, 0)}{r.coverage < 0.999 ? ` · ${nf(r.coverage * 100, 0)}% known` : ""}</text>
            </g>
          );
        })}
      </svg>
      <Tip tip={tip} />
    </div>
  );
}
