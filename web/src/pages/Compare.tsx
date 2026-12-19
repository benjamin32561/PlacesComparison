/**
 * Pinned places side by side with Tel Aviv: a strip per measure with a dot per place, values and differences.
 */

import { X } from "lucide-react";
import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router";

import { useMoney } from "../api/queries";
import { StackedMoney } from "../charts/MoneyCharts";
import { DiffChip, EvidenceValue, FitStrip, ZoneDot } from "../components/marks";
import { ErrorState, Loading, PageHead, Segmented } from "../components/ui";
import { BASE, byTheme, HOME, norm, statsOf } from "../lib/data";
import { money as formatMoney } from "../lib/format";
import { useData } from "../lib/useData";
import { MAX_PINS, useUi } from "../store/ui";

const PIN_COLORS = ["oklch(0.55 0.14 35)", "oklch(0.55 0.13 145)", "oklch(0.52 0.15 295)", "oklch(0.62 0.13 80)", "oklch(0.55 0.13 330)", "oklch(0.55 0.10 200)"];

/**
 * The compare page.
 *
 * @returns The page.
 */
export default function Compare() {
  const { data, error } = useData();
  const money = useMoney();
  const ui = useUi();
  const nav = useNavigate();
  const [mode, setMode] = useState<"headline" | "all" | "basket">("headline");
  const [q, setQ] = useState("");
  const cities = useMemo(() => data?.places.filter((p) => p.kind === "city").map((p) => p.id) ?? [], [data]);
  if (error) return <ErrorState error={error} />;
  if (!data) return <Loading />;
  const pins = ui.pins.filter((id) => data.byId[id] && id !== BASE);
  const cols = [{ id: BASE, color: HOME }, ...pins.map((id, i) => ({ id, color: PIN_COLORS[i % PIN_COLORS.length] }))];
  const hits = q.trim() ? data.places.filter((p) => !pins.includes(p.id) && p.id !== BASE && norm(`${p.name} ${p.country}`).includes(norm(q))).slice(0, 8) : [];
  const measures = mode === "headline" ? data.headline : mode === "basket" ? data.meta.measures.filter((m) => m.sku) : data.meta.measures.filter((m) => !m.sku);
  const suggestions = ["uk-london", "us-nyc-manhattan", "de-berlin", "nl-amsterdam", "ca-toronto", "ch-zurich", "fr-paris", "us-miami"].filter((id) => data.byId[id] && !pins.includes(id));

  return (
    <div className="pagepad" style={{ maxWidth: "none" }}>
      <PageHead
        title="Compare"
        lede={`Up to ${MAX_PINS} places beside Tel Aviv. Each strip holds every city; the coloured dots are your places and the blue tick is Tel Aviv. Differences are against Tel Aviv, not a judgement.`}
        actions={<Segmented label="Measures" value={mode} onChange={setMode} options={[{ id: "headline", label: "Headline" }, { id: "all", label: "Every measure" }, { id: "basket", label: "Basket lines" }]} />}
      />
      <div className="toolbar" style={{ marginBottom: 16 }}>
        <span className="chip" style={{ borderColor: HOME, cursor: "default" }}><span className="zdot" style={{ background: HOME }} />Tel Aviv</span>
        {pins.map((id, i) => (
          <span key={id} className="chip" style={{ paddingRight: 4 }}>
            <span className="zdot" style={{ background: PIN_COLORS[i % PIN_COLORS.length] }} />
            <Link to={`/place/${id}`}>{data.byId[id].name}</Link>
            <button type="button" className="btn quiet sm" style={{ height: 20, padding: "0 4px" }} onClick={() => ui.togglePin(id)} aria-label={`Remove ${data.byId[id].name}`}><X size={13} /></button>
          </span>
        ))}
        <div style={{ position: "relative" }}>
          <input className="input" style={{ width: 230 }} placeholder={pins.length >= MAX_PINS ? "Six places is the most" : "Add a place"} disabled={pins.length >= MAX_PINS} value={q} onChange={(e) => setQ(e.target.value)} aria-label="Add a place" />
          {hits.length > 0 && (
            <div className="pop" style={{ position: "absolute", top: 36, left: 0, width: 280, padding: 4 }}>
              {hits.map((p) => (
                <button key={p.id} type="button" className="btn quiet" style={{ width: "100%", justifyContent: "flex-start" }} onClick={() => { ui.togglePin(p.id); setQ(""); }}>
                  <ZoneDot zone={p.zone} />{p.name}<span className="muted" style={{ marginLeft: "auto", fontSize: 12 }}>{p.kind === "city" ? p.country : "suburb"}</span>
                </button>
              ))}
            </div>
          )}
        </div>
        {pins.length > 0 && <button type="button" className="btn quiet" onClick={() => ui.setPins([])}>Clear</button>}
      </div>
      {!pins.length ? (
        <div className="panel panel-pad">
          <h3 className="sub">Nothing pinned yet</h3>
          <p className="note">Tick places on the board, press Pin on a place page, or start with one of these.</p>
          <div className="toolbar" style={{ marginTop: 10, gap: 6 }}>
            {suggestions.map((id) => <button key={id} type="button" className="chip" onClick={() => ui.togglePin(id)}><ZoneDot zone={data.byId[id].zone} />{data.byId[id].name}</button>)}
          </div>
        </div>
      ) : (
        <>
          {money.data && (
            <section className="panel panel-pad" style={{ marginBottom: 18 }}>
              <h3 className="sub">Where {formatMoney(data.salary, "USD", 0)} goes</h3>
              <StackedMoney gross={data.salary} rows={money.data} ids={cols.map((c) => c.id)} byId={data.byId} onPick={(id) => nav(`/place/${id}`)} />
            </section>
          )}
          <div className="tablewrap">
            <table className="tbl">
              <thead>
                <tr>
                  <th className="l place">Measure</th>
                  <th className="l">Where they sit among all cities</th>
                  {cols.map((c) => (
                    <th key={c.id}>
                      <span style={{ display: "inline-flex", alignItems: "center", gap: 6, font: "600 13px var(--font-sans)", color: "var(--color-ink)" }}>
                        <span className="zdot" style={{ background: c.color }} />{data.byId[c.id].name}
                      </span>
                      <small>{data.byId[c.id].kind === "city" ? data.byId[c.id].country : "suburb"}</small>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {byTheme(measures, data.meta.themes).map(([theme, ms]) => [
                  <tr key={`t-${theme}`}><td colSpan={cols.length + 2} className="l" style={{ font: "600 12px var(--font-sans)", color: "var(--color-home-strong)", paddingTop: 16, background: "var(--color-bg)" }}>{theme}</td></tr>,
                  ...ms.filter((m) => cols.some((c) => data.values[c.id]?.[m.id]?.v !== undefined)).map((m) => {
                    const st = statsOf(data.values, m, cities);
                    const dots = cols.slice(1).map((c) => ({ v: data.values[c.id]?.[m.id]?.v, color: c.color, label: data.byId[c.id].name })).filter((d): d is { v: number; color: string; label: string } => d.v !== undefined);
                    return (
                      <tr key={m.id}>
                        <td className="l place"><div style={{ minWidth: 170 }}>{m.label}<div className="note" style={{ margin: 0, fontSize: 11 }}>{m.unit}</div></div></td>
                        <td className="l" style={{ width: "34%", minWidth: 220 }}><FitStrip st={st} height={22} dots={dots} /></td>
                        {cols.map((c) => {
                          const e = data.values[c.id]?.[m.id];
                          return (
                            <td key={c.id} style={{ verticalAlign: "middle" }}>
                              <div><EvidenceValue m={m} place={c.id} entry={e} /></div>
                              {c.id !== BASE && <DiffChip m={m} v={e?.v} base={data.values[BASE]?.[m.id]?.v} />}
                            </td>
                          );
                        })}
                      </tr>
                    );
                  }),
                ])}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
