/**
 * One place against Tel Aviv: profile, strips by theme, money, getting there, climate, basket, suburbs, every field.
 */

import * as d3 from "d3";
import { GitCompare, Map as MapIcon, Plane, Star } from "lucide-react";
import { useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import { useBasket, useMoney, usePlaceDetail } from "../api/queries";
import type { Measure } from "../api/types";
import { useTip, useWidth } from "../charts/hooks";
import { Waterfall } from "../charts/MoneyCharts";
import { ratioColor } from "../charts/Heatmap";
import { BasketParts, basketTaxWords } from "../components/BasketParts";
import { DiffChip, EvidenceValue, FitStrip, ZoneDot } from "../components/marks";
import { ErrorState, Loading, PageHead, Segmented, Tip } from "../components/ui";
import { ABOVE, BASE, BELOW, byTheme, statsOf } from "../lib/data";
import { fmt, hm, money, nf, taxText } from "../lib/format";
import { useData, type Data } from "../lib/useData";
import { useUi } from "../store/ui";

const DOMAIN_LABEL: Record<string, string> = {
  tax: "Tax", till: "Basket", rent: "Rent", crime: "Crime and safety", cars: "Cars",
  "place-facts": "Place facts", flights: "Flights to Tel Aviv", healthcare: "Healthcare", climate: "Climate", antisemitism: "Antisemitism",
};

/**
 * The place page.
 *
 * @returns The page.
 */
export default function PlacePage() {
  const { id = "" } = useParams();
  const { data, error } = useData();
  const detail = usePlaceDetail(id);
  const moneyQ = useMoney();
  const ui = useUi();
  const nav = useNavigate();
  const [scope, setScope] = useState<"headline" | "all">("headline");

  if (error) return <ErrorState error={error} />;
  if (!data) return <Loading />;
  const p = data.byId[id];
  if (!p) return <div className="state"><h2>No place with the id “{id}”</h2><p><Link to="/">Back to the board</Link></p></div>;
  const parent = p.parent_id ? data.byId[p.parent_id] : undefined;
  const home = id === BASE;
  const cities = data.places.filter((q) => q.kind === "city").map((q) => q.id);
  const shown = scope === "headline" ? data.headline : data.meta.measures.filter((m) => !m.sku);

  return (
    <div className="pagepad">
      <PageHead
        crumbs={<><Link to="/">Board</Link> / {p.zone} / {p.country}{parent ? <> / <Link to={`/place/${parent.id}`}>{parent.name}</Link></> : null}</>}
        title={<>{p.name}{home ? <span className="muted" style={{ fontWeight: 400 }}> · home</span> : null}</>}
        lede={
          <>
            {p.kind === "city" ? `City in ${p.country}` : `Suburb of ${parent?.name ?? ""}`} · {p.zone}
            {p.children.length > 0 && <> · suburbs: {p.children.map((c, i) => <span key={c}>{i ? ", " : ""}<Link className="v-link" to={`/place/${c}`} style={{ color: "var(--color-home-strong)", textDecoration: "underline" }}>{data.byId[c]?.name}</Link></span>)}</>}
            {p.kind === "suburb" && <> · where the suburb has no figure of its own, the nearest city's is shown with an <span className="est">est</span> tag</>}
          </>
        }
        actions={
          <>
            {!home && (
              <button type="button" className="btn" onClick={() => ui.togglePin(id)} aria-pressed={ui.pins.includes(id)}>
                <Star size={15} fill={ui.pins.includes(id) ? "currentColor" : "none"} aria-hidden="true" />
                {ui.pins.includes(id) ? "Pinned" : "Pin to compare"}
              </button>
            )}
            <Link className="btn" to={`/map?focus=${id}`}><MapIcon size={15} aria-hidden="true" />On the map</Link>
            {!home && (
              <button type="button" className="btn primary" onClick={() => { if (!ui.pins.includes(id)) ui.togglePin(id); nav("/compare"); }}>
                <GitCompare size={15} aria-hidden="true" />Compare with Tel Aviv
              </button>
            )}
          </>
        }
      />

      {!home && <Profile data={data} id={id} />}

      <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 1fr) 380px", gap: 32, alignItems: "start" }} className="place-grid">
        <section>
          <header style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", marginBottom: 4, gap: 12, flexWrap: "wrap" }}>
            <div>
              <h2 className="sec">Where {p.name} sits</h2>
              <p className="note">Each strip holds every city. The blue tick is Tel Aviv; the dot is {p.name}. Teal is below Tel Aviv, plum above; neither means better.</p>
            </div>
            <Segmented label="Measures shown" value={scope} onChange={setScope} options={[{ id: "headline", label: "Headline" }, { id: "all", label: "Every measure" }]} />
          </header>
          {byTheme(shown, data.meta.themes).map(([theme, ms]) => (
            <div key={theme}>
              <div style={{ font: "600 12px var(--font-sans)", color: "var(--color-ink-2)", margin: "18px 0 4px", paddingBottom: 5, borderBottom: "1px solid var(--color-rule)" }}>{theme}</div>
              {ms.map((m) => <SitsRow key={m.id} data={data} m={m} id={id} cities={cities} />)}
            </div>
          ))}
        </section>
        <aside style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {moneyQ.data?.[id] && (
            <div className="panel panel-pad">
              <h3 className="sub">A year at {money(data.salary, "USD", 0)} gross</h3>
              <p className="note">What the law and the 45 m² flat take. Not a full cost of living.</p>
              <MoneyTable data={data} id={id} />
              {!home && moneyQ.data[BASE] && <Waterfall row={moneyQ.data[id]} base={moneyQ.data[BASE]} name={p.name} />}
              <Link className="btn sm" to="/money" style={{ marginTop: 10 }}>Money for every place</Link>
            </div>
          )}
          <FlightCard data={data} id={id} />
          <ClimateCard data={data} id={id} />
        </aside>
      </div>

      <BasketSummary data={data} id={id} />

      {p.children.length > 0 && <Suburbs data={data} id={id} />}

      <section className="section">
        <header><div><h2 className="sec">Every field, with its source</h2><p className="note">Click a row for its source, read date and note.</p></div></header>
        {detail.isLoading && <div className="skel" style={{ height: 200 }} />}
        {detail.data && Object.entries(detail.data.domains).map(([d, row]) => <FieldGroup key={d} domain={d} row={row} place={id} />)}
      </section>
    </div>
  );
}

/**
 * The profile: every headline measure as a bar of the percentage difference from Tel Aviv.
 *
 * @param props.data - Base data.
 * @param props.id - Place id.
 * @returns The chart section.
 */
function Profile({ data, id }: { data: Data; id: string }) {
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const items = data.headline
    .map((m) => ({ m, v: data.values[id]?.[m.id]?.v, b: data.values[BASE]?.[m.id]?.v }))
    .filter((d): d is { m: Measure; v: number; b: number } => d.v !== undefined && d.b !== undefined && d.b !== 0 && d.m.kind !== "celsius");
  const rowH = 22, left = 170, H = items.length * rowH + 30;
  const x = d3.scaleLinear([-100, 100], [left, width - 24]).clamp(true);
  if (!items.length) return null;
  return (
    <section className="panel panel-pad" style={{ marginBottom: 28 }}>
      <h2 className="sec">{data.byId[id].name} against Tel Aviv, in one view</h2>
      <p className="note">Each bar is the difference from Tel Aviv in percent of Tel Aviv's value, capped at ±100%. Left is lower, right is higher. Temperatures are left out (a percent of a temperature means nothing).</p>
      <div ref={ref} style={{ marginTop: 10 }}>
        <svg className="chart" width={width} height={H} role="img" aria-label="Percent difference from Tel Aviv per measure">
          {[-100, -50, 0, 50, 100].map((t) => (
            <g key={t}>
              <line x1={x(t)} x2={x(t)} y1={0} y2={H - 20} stroke={t === 0 ? "var(--color-home)" : "var(--color-rule)"} strokeWidth={t === 0 ? 2 : 1} />
              <text x={x(t)} y={H - 6} textAnchor="middle">{t > 0 ? `+${t}%` : `${t}%`}</text>
            </g>
          ))}
          {items.map(({ m, v, b }, i) => {
            const pct = ((v - b) / Math.abs(b)) * 100;
            const inside = Math.abs(pct) >= 80;
            const y = 4 + i * rowH;
            return (
              <g key={m.id} onMouseMove={(e) => show(e, <><b>{m.label}</b><div className="r"><span>{data.byId[id].name}</span><span>{fmt(m.kind, v)}</span></div><div className="r"><span>Tel Aviv</span><span>{fmt(m.kind, b)}</span></div><div className="r"><span>difference</span><span>{pct > 0 ? "+" : ""}{nf(pct, 0)}%</span></div></>)} onMouseLeave={hide}>
                <text x={left - 8} y={y + 13} textAnchor="end" style={{ fontSize: 12, fill: "var(--color-ink)" }}>{m.label}</text>
                <rect x={Math.min(x(0), x(pct))} y={y + 3} width={Math.max(1.5, Math.abs(x(pct) - x(0)))} height={rowH - 8} rx={2} fill={pct < 0 ? BELOW : ABOVE} opacity={0.85} />
                <text x={inside ? (pct < 0 ? x(pct) + 6 : x(pct) - 6) : pct < 0 ? x(pct) - 5 : x(pct) + 5} y={y + 13} textAnchor={(pct < 0) !== inside ? "end" : "start"} style={{ fontSize: 11, fill: inside ? "#fff" : "var(--color-ink-2)", fontWeight: inside ? 600 : 400 }}>
                  {pct > 0 ? "+" : ""}{Math.abs(pct) >= 1000 ? `${nf(pct / 100, 0)}×` : `${nf(pct, 0)}%`}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
      <Tip tip={tip} />
    </section>
  );
}

/**
 * One measure row: label, value with evidence, difference, strip, Tel Aviv's value.
 *
 * @param props.data - Base data.
 * @param props.m - Measure.
 * @param props.id - Place id.
 * @param props.cities - City ids for the strip.
 * @returns The row.
 */
function SitsRow({ data, m, id, cities }: { data: Data; m: Measure; id: string; cities: string[] }) {
  const st = useMemo(() => statsOf(data.values, m, cities), [data.values, m, cities]);
  const e = data.values[id]?.[m.id];
  const b = data.values[BASE]?.[m.id]?.v;
  return (
    <div style={{ display: "grid", gridTemplateColumns: "170px 170px minmax(120px, 1fr) 120px", alignItems: "center", gap: 12, padding: "5px 0", borderBottom: "1px solid oklch(0.95 0.004 250)" }}>
      <div style={{ fontSize: 13.5 }}>{m.label}<div className="note" style={{ margin: 0, fontSize: 11.5 }}>{m.unit}</div></div>
      <div style={{ font: "500 14px var(--font-sans)", whiteSpace: "nowrap", display: "flex", alignItems: "center", gap: 6 }}>
        {e?.v === undefined ? <span className="gap" style={{ fontWeight: 400, fontSize: 12, whiteSpace: "normal" }} title={e?.g}>{(e?.g ?? "no value").slice(0, 60)}</span> : <EvidenceValue m={m} place={id} entry={e} />}
        {id !== BASE && <DiffChip m={m} v={e?.v} base={b} />}
      </div>
      <FitStrip st={st} value={e?.v} height={20} />
      <div style={{ fontSize: 12, color: "var(--color-home-strong)", textAlign: "right", whiteSpace: "nowrap" }}>{id === BASE ? "" : `Tel Aviv ${b === undefined ? "—" : fmt(m.kind, b)}`}</div>
    </div>
  );
}

/**
 * The money parts as a two-column table against Tel Aviv.
 *
 * @param props.data - Base data.
 * @param props.id - Place id.
 * @returns The table.
 */
function MoneyTable({ data, id }: { data: Data; id: string }) {
  const rows: [string, string][] = [["Income tax A", "A_usd"], ["Forced savings B", "B_usd"], ["Renter levy E", "E_usd"], ["Basket tax D", "D_usd"], ["Health bill", "health_pub"], ["Other health", "health_other"], ["Rent, 45 m² × 12", "flat45"]];
  const val = (pid: string, mid: string) => {
    const v = data.values[pid]?.[mid]?.v;
    return v === undefined ? undefined : mid === "flat45" ? v * 12 : v;
  };
  const left = (pid: string) => data.salary - rows.reduce((a, [, mid]) => a + (val(pid, mid) ?? 0), 0);
  const take = (v: number) => (Math.round(v) === 0 ? "$0" : `−${money(v, "USD", 0)}`);
  return (
    <table className="tbl" style={{ fontSize: 13, margin: "8px 0 14px" }}>
      <thead><tr><th className="l" /><th>{data.byId[id].name}</th>{id !== BASE && <th>Tel Aviv</th>}</tr></thead>
      <tbody>
        <tr><td className="l">Gross pay</td><td>{money(data.salary, "USD", 0)}</td>{id !== BASE && <td style={{ color: "var(--color-home-strong)" }}>{money(data.salary, "USD", 0)}</td>}</tr>
        {rows.map(([l, mid]) => {
          const v = val(id, mid), b = val(BASE, mid);
          return <tr key={mid}><td className="l">{l}</td><td>{v === undefined ? <span className="gap">—</span> : take(v)}</td>{id !== BASE && <td style={{ color: "var(--color-home-strong)" }}>{b === undefined ? "—" : take(b)}</td>}</tr>;
        })}
        <tr><td className="l"><b>Left</b></td><td><b>{money(left(id), "USD", 0)}</b></td>{id !== BASE && <td style={{ color: "var(--color-home-strong)" }}><b>{money(left(BASE), "USD", 0)}</b></td>}</tr>
      </tbody>
    </table>
  );
}

/**
 * The flight to Tel Aviv as a boarding card.
 *
 * @param props.data - Base data.
 * @param props.id - Place id.
 * @returns The card.
 */
function FlightCard({ data, id }: { data: Data; id: string }) {
  const p = data.byId[id];
  const v = (mid: string) => data.values[id]?.[mid];
  if (p.zone === "Israel") return <div className="panel panel-pad"><h3 className="sub">Getting there</h3><p className="note">{p.name} is in Israel; Tel Aviv is a drive away.</p></div>;
  const ap = p.airport ? data.meta.airports[p.airport] : undefined;
  const fl = v("flight"), fare = v("fare"), stops = v("stops");
  return (
    <div className="panel panel-pad">
      <h3 className="sub">Getting there</h3>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", margin: "12px 0 10px" }}>
        <div><div className="mono" style={{ fontSize: 26, fontWeight: 500 }}>{p.airport ?? "—"}</div><div className="note" style={{ margin: 0 }}>{ap?.name ?? p.name}</div></div>
        <Plane size={18} color="var(--color-ink-3)" aria-hidden="true" />
        <div style={{ textAlign: "right" }}><div className="mono" style={{ fontSize: 26, fontWeight: 500, color: "var(--color-home-strong)" }}>TLV</div><div className="note" style={{ margin: 0 }}>Ben Gurion</div></div>
      </div>
      <div className="grid-2" style={{ gap: 10, fontSize: 13 }}>
        <div><div className="muted" style={{ fontSize: 12 }}>One way</div><b style={{ fontWeight: 500, fontSize: 15 }}>{fl?.v !== undefined ? <EvidenceValue m={data.measure.flight} place={id} entry={fl} /> : "—"}</b></div>
        <div><div className="muted" style={{ fontSize: 12 }}>Stops</div><b style={{ fontWeight: 500, fontSize: 15 }}>{stops?.v === undefined ? "—" : stops.v === 0 ? "Nonstop" : stops.v}</b></div>
        <div><div className="muted" style={{ fontSize: 12 }}>Fare, return</div><b style={{ fontWeight: 500, fontSize: 15 }}>{fare?.v !== undefined ? <EvidenceValue m={data.measure.fare} place={id} entry={fare} /> : "—"}</b></div>
        <div><div className="muted" style={{ fontSize: 12 }}>Tel Aviv to {p.name}</div><span className="note">{fl?.v !== undefined ? `${hm(fl.v * 2)} of flying, there and back` : "no published time"}</span></div>
      </div>
    </div>
  );
}

/**
 * Coldest and hottest month as bands against Tel Aviv, with daylight and rain.
 *
 * @param props.data - Base data.
 * @param props.id - Place id.
 * @returns The card.
 */
function ClimateCard({ data, id }: { data: Data; id: string }) {
  const { ref, width } = useWidth(340);
  const g = (pid: string, mid: string) => data.values[pid]?.[mid]?.v;
  const x = d3.scaleLinear([-15, 35], [12, width - 12]);
  const band = (pid: string, y: number, color: string, label: string) => {
    const a = g(pid, "coldest"), b = g(pid, "hottest");
    if (a === undefined || b === undefined) return null;
    return (
      <g>
        <rect x={x(a)} y={y} width={Math.max(2, x(b) - x(a))} height={10} rx={5} fill={color} />
        <text x={x(a) - 4} y={y + 9} textAnchor="end">{nf(a, 1)}°</text>
        <text x={x(b) + 4} y={y + 9}>{nf(b, 1)}°</text>
        <text x={(x(a) + x(b)) / 2} y={y - 4} textAnchor="middle" style={{ fill: "var(--color-ink-2)" }}>{label}</text>
      </g>
    );
  };
  return (
    <div className="panel panel-pad">
      <h3 className="sub">Climate</h3>
      <p className="note">Coldest to hottest month mean, 1991–2020.</p>
      <div ref={ref}>
        <svg className="chart" width={width} height={112} role="img" aria-label="Coldest and hottest month">
          {[-10, 0, 10, 20, 30].map((t) => <g key={t}><line x1={x(t)} x2={x(t)} y1={8} y2={92} stroke="var(--color-rule)" /><text x={x(t)} y={106} textAnchor="middle">{t}°</text></g>)}
          {band(id, 28, "var(--color-ink)", data.byId[id].name)}
          {id !== BASE && band(BASE, 68, "var(--color-home)", "Tel Aviv")}
        </svg>
      </div>
      <div className="grid-2" style={{ gap: 10, fontSize: 13, marginTop: 6 }}>
        {(["daylight", "precip"] as const).map((mid) => (
          <div key={mid}>
            <div className="muted" style={{ fontSize: 12 }}>{data.measure[mid].label}</div>
            <b style={{ fontWeight: 500, fontSize: 15 }}><EvidenceValue m={data.measure[mid]} place={id} entry={data.values[id]?.[mid]} />{mid === "precip" ? " mm" : ""}</b>
            {id !== BASE && <div className="note" style={{ margin: 0 }}>Tel Aviv {g(BASE, mid) === undefined ? "—" : fmt(data.measure[mid].kind, g(BASE, mid)!)}{mid === "precip" ? " mm" : ""}</div>}
          </div>
        ))}
      </div>
    </div>
  );
}

/**
 * The basket summary: priced lines, D, and each line's price against Tel Aviv as a dot chart.
 *
 * @param props.data - Base data.
 * @param props.id - Place id.
 * @returns The section.
 */
function BasketSummary({ data, id }: { data: Data; id: string }) {
  const basket = useBasket();
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const open = useUi((s) => s.openEvidence);
  if (!basket.data) return <section className="section"><div className="skel" style={{ height: 120 }} /></section>;
  const row = basket.data.rows[id] ?? {}, base = basket.data.rows[BASE] ?? {};
  const priced = basket.data.skus.filter((s) => row[s.id]?.v !== undefined).length;
  const items = basket.data.skus.map((s) => ({ s, v: row[s.id]?.p, b: base[s.id]?.p })).filter((d) => d.v !== undefined && d.b !== undefined) as { s: import("../api/types").Sku; v: number; b: number }[];
  const taxWords = basketTaxWords(basket.data, id);
  items.sort((a, b) => a.v / a.b - b.v / b.b);
  const left = 190, rowH = 15, H = items.length * rowH + 34;
  const x = d3.scaleLog([1 / 3, 3], [left, width - 60]).clamp(true);
  const D = data.values[id]?.D_usd;
  return (
    <section className="section">
      <header>
        <div>
          <h2 className="sec">The basket against Tel Aviv</h2>
          <p className="note">{priced} of 44 lines priced{taxWords ? `. Tax: ${taxWords}` : ""}. Below, each line's price at the till as a multiple of Tel Aviv's (log scale): left is cheaper, right is dearer. Click a line for its source.</p>
        </div>
        <div className="toolbar">
          <span>Basket tax D: <b>{D?.v === undefined ? <span className="gap">needs all 44 lines</span> : <EvidenceValue m={data.measure.D_usd} place={id} entry={D} />}</b></span>
          <Link className="btn" to={`/basket?place=${id}`}>Open the basket</Link>
        </div>
      </header>
      <div style={{ marginBottom: 12 }}><BasketParts data={data} id={id} /></div>
      {id !== BASE && items.length > 0 && (
        <div ref={ref} className="panel panel-pad">
          <svg className="chart" width={width - 36} height={H} role="img" aria-label="Basket lines against Tel Aviv">
            {[1 / 3, 0.5, 1, 2, 3].map((t) => (
              <g key={t}>
                <line x1={x(t)} x2={x(t)} y1={0} y2={H - 22} stroke={t === 1 ? "var(--color-home)" : "var(--color-rule)"} strokeWidth={t === 1 ? 2 : 1} />
                <text x={x(t)} y={H - 6} textAnchor="middle">{t === 1 ? "Tel Aviv" : `×${t < 1 ? nf(t, 2) : t}`}</text>
              </g>
            ))}
            {items.map(({ s, v, b }, i) => (
              <g key={s.id} style={{ cursor: "pointer" }} onClick={() => open({ place: id, measure: `sku_${s.id}` })}
                onMouseMove={(e) => show(e, <><b>{s.name}</b><div className="r"><span>{data.byId[id].name}, at the till</span><span>{money(v, "USD")}</span></div>{row[s.id]?.t && <div className="r"><span>Tax</span><span>{taxText(row[s.id].t!)}</span></div>}<div className="r"><span>Tel Aviv</span><span>{money(b, "USD")}</span></div></>)} onMouseLeave={hide}>
                <text x={left - 8} y={4 + i * rowH + 10} textAnchor="end" style={{ fontSize: 11.5, fill: "var(--color-ink)" }}>{s.name.split(",")[0].split(" (")[0]}</text>
                <line x1={x(1)} x2={x(v / b)} y1={4 + i * rowH + 6} y2={4 + i * rowH + 6} stroke={ratioColor(v / b)} strokeWidth={3} />
                <circle cx={x(v / b)} cy={4 + i * rowH + 6} r={4} fill={ratioColor(v / b)} stroke="var(--color-ink)" strokeOpacity={0.3} />
              </g>
            ))}
          </svg>
          <Tip tip={tip} />
        </div>
      )}
    </section>
  );
}

/**
 * The city's suburbs side by side with the city on the headline measures.
 *
 * @param props.data - Base data.
 * @param props.id - City id.
 * @returns The section.
 */
function Suburbs({ data, id }: { data: Data; id: string }) {
  const ids = [id, ...data.byId[id].children];
  const ms = data.headline.filter((m) => ["A_pct", "E_usd", "D_usd", "rent_m2", "homicide", "burglary", "flight", "coldest"].includes(m.id));
  return (
    <section className="section">
      <header><div><h2 className="sec">Suburbs of {data.byId[id].name}</h2><p className="note">A suburb's own figure where it has one; otherwise the city's, tagged est.</p></div></header>
      <div className="tablewrap">
        <table className="tbl">
          <thead><tr><th className="l">Place</th>{ms.map((m) => <th key={m.id}>{m.label}<small>{m.unit}</small></th>)}</tr></thead>
          <tbody>
            {ids.map((pid) => (
              <tr key={pid}>
                <td className="l"><Link to={`/place/${pid}`} style={{ display: "flex", gap: 8, alignItems: "center" }}><ZoneDot zone={data.byId[pid].zone} /><b style={{ fontWeight: pid === id ? 600 : 500 }}>{data.byId[pid].name}</b></Link></td>
                {ms.map((m) => <td key={m.id}><EvidenceValue m={m} place={pid} entry={data.values[pid]?.[m.id]} /></td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

/**
 * Every cell of one topic as clickable rows.
 *
 * @param props.domain - Topic.
 * @param props.row - The place's row in that topic.
 * @param props.place - Place id.
 * @returns A collapsible group.
 */
function FieldGroup({ domain, row, place }: { domain: string; row: Record<string, unknown>; place: string }) {
  const open = useUi((s) => s.openEvidence);
  const cells: { path: string[]; cell: Record<string, unknown> | null; plain?: unknown }[] = [];
  const walk = (o: Record<string, unknown>, path: string[]) => {
    for (const [k, v] of Object.entries(o)) {
      if (v && typeof v === "object" && !Array.isArray(v)) {
        if ("value" in (v as object)) cells.push({ path: [...path, k], cell: v as Record<string, unknown> });
        else walk(v as Record<string, unknown>, [...path, k]);
      } else if (v !== null && v !== "") cells.push({ path: [...path, k], cell: null, plain: v });
    }
  };
  walk(row, []);
  const filled = cells.filter((c) => c.cell && c.cell.value !== null).length;
  const gaps = cells.filter((c) => c.cell && c.cell.value === null).length;
  return (
    <details style={{ borderTop: "1px solid var(--color-rule)" }}>
      <summary style={{ cursor: "pointer", padding: "11px 2px", display: "flex", justifyContent: "space-between", font: "600 15px var(--font-sans)" }}>
        {DOMAIN_LABEL[domain] ?? domain}
        <span className="note" style={{ margin: 0 }}>{filled} filled · {gaps} gaps</span>
      </summary>
      <div style={{ paddingBottom: 10 }}>
        {cells.map(({ path, cell, plain }) => {
          const value = cell ? cell.value : plain;
          const src = cell ? String(cell.source ?? cell.url ?? "") : "";
          let host = "";
          try { host = src.startsWith("http") ? new URL(src).hostname.replace(/^www\./, "") : ""; } catch { host = ""; }
          return (
            <div key={path.join(".")} onClick={() => cell && open({ place, domain, path, label: path.join(" › ").replace(/_/g, " ") })}
              style={{ display: "grid", gridTemplateColumns: "260px minmax(0, 1fr) 170px", gap: 14, padding: "6px 4px", borderTop: "1px solid oklch(0.95 0.004 250)", cursor: cell ? "pointer" : "default", fontSize: 13 }}>
              <span className="mono" style={{ fontSize: 11.5, color: "var(--color-ink-3)" }}>{path.join(" › ")}</span>
              <span style={{ overflowWrap: "anywhere" }}>{value === null ? <span className="gap">{String(cell?.gap ?? "no value").slice(0, 160)}</span> : typeof value === "number" ? value.toLocaleString("en-US") : String(value).slice(0, 240)}</span>
              <span className="muted" style={{ fontSize: 11.5, textAlign: "right", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{host}</span>
            </div>
          );
        })}
      </div>
    </details>
  );
}
