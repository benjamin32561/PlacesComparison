/**
 * One measure across every place: swarm by zone, histogram, ranking, and the gaps grouped by reason.
 */

import { useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import { Histogram, RankedBars, Swarm } from "../charts/Distribution";
import { ZoneDot } from "../components/marks";
import { ErrorState, Loading, PageHead, Segmented } from "../components/ui";
import { byTheme, isTagged, norm, statsOf } from "../lib/data";
import { fmt } from "../lib/format";
import { useData } from "../lib/useData";
import { useUi } from "../store/ui";

/**
 * The measures page.
 *
 * @returns The page.
 */
export default function Measures() {
  const { id } = useParams();
  const { data, error } = useData();
  const nav = useNavigate();
  const open = useUi((s) => s.openEvidence);
  const [q, setQ] = useState("");
  const [log, setLog] = useState(false);
  const [order, setOrder] = useState<"desc" | "asc">("desc");
  const m = data?.measure[id ?? "rent_m2"] ?? data?.measure.rent_m2;
  const ids = useMemo(() => data?.visible.map((p) => p.id) ?? [], [data]);
  const st = useMemo(() => (data && m ? statsOf(data.values, m, ids) : null), [data, m, ids]);

  if (error) return <ErrorState error={error} />;
  if (!data || !m) return <Loading />;

  const skewed = !!st && st.min > 0 && st.max / st.min > 30;
  const ranked = st ? (order === "desc" ? [...st.pts].reverse() : st.pts).map((p) => p.id) : [];
  const missing = ids.filter((pid) => data.values[pid]?.[m.id]?.v === undefined);
  const reasons = new Map<string, string[]>();
  for (const pid of missing) {
    const g = data.values[pid]?.[m.id]?.g ?? "no value";
    reasons.set(g, [...(reasons.get(g) ?? []), pid]);
  }
  const estimates = ids.filter((pid) => isTagged(data.values[pid]?.[m.id])).length;
  const pick = (pid: string) => open({ place: pid, measure: m.id });

  return (
    <div className="with-rail" style={{ gridTemplateColumns: "260px minmax(0, 1fr)" }}>
      <aside className="rail" aria-label="Measures">
        <input className="input" style={{ width: "100%", marginBottom: 6 }} placeholder={`Search ${data.meta.measures.length} measures`} value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search measures" />
        {byTheme(data.meta.measures.filter((x) => !q || norm(`${x.label} ${x.theme}`).includes(norm(q))), data.meta.themes).map(([theme, ms]) => (
          <div key={theme}>
            <div style={{ font: "600 11.5px var(--font-sans)", color: "var(--color-ink-3)", padding: "14px 8px 4px" }}>{theme}</div>
            {ms.map((x) => (
              <Link key={x.id} to={`/measures/${x.id}`} style={{ display: "block", padding: "5px 8px", borderRadius: 6, fontSize: 13, background: x.id === m.id ? "var(--color-home-tint)" : undefined, color: x.id === m.id ? "var(--color-home-strong)" : "var(--color-ink-2)", fontWeight: x.id === m.id ? 600 : 400 }}>
                {x.label}
              </Link>
            ))}
          </div>
        ))}
      </aside>
      <div className="pagepad">
        <select className="input rail-pick" value={m.id} onChange={(e) => nav(`/measures/${e.target.value}`)} aria-label="Measure">
          {byTheme(data.meta.measures, data.meta.themes).map(([t, ms]) => (
            <optgroup key={t} label={t}>{ms.map((x) => <option key={x.id} value={x.id}>{x.label}</option>)}</optgroup>
          ))}
        </select>
        <PageHead
          crumbs={<>{m.theme} · {m.unit}</>}
          title={m.label}
          lede={m.description}
          actions={
            <div style={{ display: "flex", gap: 22 }}>
              {[
                ["Tel Aviv", st?.base === undefined ? "—" : fmt(m.kind, st.base), true],
                ["Median", st ? fmt(m.kind, st.median) : "—", false],
                ["Range", st ? `${fmt(m.kind, st.min)} – ${fmt(m.kind, st.max)}` : "—", false],
                ["With a value", `${st?.n ?? 0} / ${ids.length}`, false],
                ["Estimates", String(estimates), false],
              ].map(([k, v, home]) => (
                <div key={String(k)}>
                  <div className="muted" style={{ fontSize: 12 }}>{k}</div>
                  <div style={{ font: "500 17px var(--font-sans)", color: home ? "var(--color-home-strong)" : undefined }}>{v}</div>
                </div>
              ))}
            </div>
          }
        />
        {!st ? (
          <div className="state">No place in these filters has a value for {m.label.toLowerCase()}.</div>
        ) : (
          <>
            <section className="panel panel-pad">
              <div className="toolbar" style={{ marginBottom: 8 }}>
                <h3 className="sub">Every place, by zone</h3>
                <span className="note" style={{ margin: 0 }}>Dashed line: Tel Aviv. Teal below it, plum above. Click a dot for its source.</span>
                <span className="spacer" />
                {skewed && <Segmented label="Scale" value={log ? "log" : "lin"} onChange={(v) => setLog(v === "log")} options={[{ id: "lin", label: "Linear" }, { id: "log", label: "Log" }]} />}
              </div>
              <Swarm m={m} st={st} values={data.values} byId={data.byId} zones={data.meta.zones} onPick={pick} log={log} />
            </section>
            <div className="grid-2" style={{ marginTop: 16 }}>
              <section className="panel panel-pad">
                <h3 className="sub">How the values spread</h3>
                <p className="note">Places per band, clipped at the 2nd and 98th percentile. The blue bar holds Tel Aviv.</p>
                <Histogram m={m} st={st} values={data.values} byId={data.byId} zones={data.meta.zones} onPick={pick} />
              </section>
              <section className="panel panel-pad">
                <h3 className="sub">Where the values come from</h3>
                <p className="note">Measured values against estimates (nearest city, wider area, built connections, assumed size).</p>
                <SourceSplit total={ids.length} values={st.n} estimates={estimates} />
              </section>
            </div>
            <section className="panel panel-pad" style={{ marginTop: 16 }}>
              <div className="toolbar" style={{ marginBottom: 8 }}>
                <h3 className="sub">Ranked</h3>
                <span className="spacer" />
                <Segmented label="Order" value={order} onChange={setOrder} options={[{ id: "desc", label: "Highest first" }, { id: "asc", label: "Lowest first" }]} />
              </div>
              <RankedBars m={m} st={st} byId={data.byId} ids={ranked} values={data.values} onPick={(pid) => nav(`/place/${pid}`)} />
            </section>
          </>
        )}
        <section className="section">
          <header><div><h2 className="sec">{missing.length ? `${missing.length} without a value, and why` : "Every place shown has a value"}</h2></div></header>
          {[...reasons.entries()].sort((a, b) => b[1].length - a[1].length).map(([why, list]) => (
            <div key={why} style={{ borderTop: "1px solid var(--color-rule)", padding: "10px 0" }}>
              <div style={{ fontSize: 13.5, color: "var(--color-ink-2)", marginBottom: 6 }}>{why} <span className="muted">· {list.length}</span></div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 5 }}>
                {list.map((pid) => (
                  <button key={pid} type="button" className="chip" onClick={() => pick(pid)}>
                    <ZoneDot zone={data.byId[pid].zone} />
                    {data.byId[pid].name}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </section>
      </div>
    </div>
  );
}

/**
 * A single bar: measured, estimated and missing shares of the shown places.
 *
 * @param props.total - Places shown.
 * @param props.values - Places with a value.
 * @param props.estimates - Of which tagged estimates.
 * @returns The bar and its legend.
 */
function SourceSplit({ total, values, estimates }: { total: number; values: number; estimates: number }) {
  const parts = [
    { label: "Measured", n: values - estimates, color: "var(--color-home)" },
    { label: "Estimate", n: estimates, color: "oklch(0.78 0.07 252)" },
    { label: "Gap with a reason", n: total - values, color: "var(--color-panel-2)" },
  ];
  return (
    <div style={{ marginTop: 14 }}>
      <div style={{ display: "flex", height: 22, borderRadius: 5, overflow: "hidden", border: "1px solid var(--color-rule)" }}>
        {parts.map((p) => p.n > 0 && <div key={p.label} style={{ width: `${(p.n / total) * 100}%`, background: p.color }} title={`${p.label}: ${p.n}`} />)}
      </div>
      <div className="legend" style={{ marginTop: 10 }}>
        {parts.map((p) => (
          <span key={p.label}><i style={{ width: 10, height: 10, borderRadius: 2, background: p.color, display: "inline-block", border: "1px solid var(--color-rule)" }} />{p.label}: {p.n} ({Math.round((p.n / Math.max(1, total)) * 100)}%)</span>
        ))}
      </div>
    </div>
  );
}
