/**
 * The 44-line basket: its three parts (groceries, eating out, clothes) against Tel Aviv, every line as a heatmap,
 * one line across places, and one place's basket with the tax on every line.
 */

import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";

import { useBasket } from "../api/queries";
import type { BasketPayload } from "../api/types";
import { DiffBars } from "../charts/DiffBars";
import { Swarm } from "../charts/Distribution";
import { Heatmap } from "../charts/Heatmap";
import { BASKET_PARTS, BasketParts, basketTaxWords, PART_NOTE } from "../components/BasketParts";
import { EstTag, GradeMark, ScopeTag, ZoneDot } from "../components/marks";
import { ErrorState, Loading, PageHead, Segmented } from "../components/ui";
import { BASE, statsOf } from "../lib/data";
import { money, nf, taxText } from "../lib/format";
import { useData, type Data } from "../lib/useData";
import { useUi } from "../store/ui";

const GROUP = { food: "Groceries", restaurant: "Eating out", clothes: "Clothes" } as const;

/**
 * The basket page.
 *
 * @returns The page.
 */
export default function Basket() {
  const { data, error } = useData();
  const q = useBasket();
  const [sp, setSp] = useSearchParams();
  const open = useUi((s) => s.openEvidence);
  const priceAs = useUi((s) => s.priceAs);
  const setPriceAs = useUi((s) => s.setPriceAs);
  const diffAs = useUi((s) => s.diffAs);
  const setDiffAs = useUi((s) => s.setDiffAs);
  const nav = useNavigate();
  const [group, setGroup] = useState<"all" | "food" | "restaurant" | "clothes">("all");
  const line = sp.get("line") ?? "big_mac";
  const place = sp.get("place") ?? "de-berlin";
  if (error || q.error) return <ErrorState error={(error ?? q.error) as Error} />;
  if (!data || !q.data) return <Loading />;
  const till = priceAs === "till";
  const skus = q.data.skus.filter((s) => group === "all" || s.group === group);
  const shown = data.visible.map((p) => p.id);
  const cityIds = data.visible.filter((p) => p.kind === "city" || p.id === BASE).map((p) => p.id);
  const heatIds = [BASE, ...cityIds.filter((id) => id !== BASE).sort((a, b) => (data.byId[a].zone + data.byId[a].name).localeCompare(data.byId[b].zone + data.byId[b].name))];
  const lm = data.measure[`sku_${line}`];
  const lst = lm ? statsOf(data.values, lm, shown) : null;
  /**
   * Set one address parameter.
   *
   * @param k - Key.
   * @param v - Value.
   */
  const setParam = (k: string, v: string) => {
    const n = new URLSearchParams(sp);
    n.set(k, v);
    setSp(n, { replace: true });
  };
  return (
    <div className="pagepad" style={{ maxWidth: "none" }}>
      <PageHead
        title="The basket"
        lede="44 everyday lines (groceries, eating out, clothes) priced in each place's own shops, bought at fixed quantities for a year. Prices are compared as paid at the till: VAT is already in shelf prices in most countries; in the US and Canada sales tax (or GST/HST) is added at the till. Every line says which tax it carries."
        actions={
          <>
            <Segmented label="Prices" value={priceAs} onChange={setPriceAs} options={[{ id: "till", label: "At the till", title: "Tax included: sales tax added where shelf prices exclude it" }, { id: "shelf", label: "On the shelf", title: "As printed on the shelf or menu" }]} />
            <Segmented label="Differences" value={diffAs} onChange={setDiffAs} options={[{ id: "amount", label: "$" }, { id: "percent", label: "%" }]} />
          </>
        }
      />

      <section>
        <h2 className="sec">The basket in three parts, a year at the till</h2>
        <p className="note">Each part at its yearly quantities, against Tel Aviv: teal is cheaper, plum dearer, cheapest first. Only places with every line of the part priced. Click a bar for the place.</p>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))", gap: 14, marginTop: 10 }}>
          {BASKET_PARTS.map(([mid, title]) => {
            const m = data.measure[mid];
            const b = data.values[BASE]?.[mid];
            const n = shown.filter((id) => id !== BASE && data.values[id]?.[mid]?.v !== undefined).length;
            return (
              <div key={mid} className="panel panel-pad">
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 8 }}>
                  <h3 className="sub">{title}</h3>
                  <span style={{ fontSize: 12.5, color: "var(--color-home-strong)" }}>Tel Aviv {b?.v === undefined ? "—" : money(b.v, "USD", 0)}</span>
                </div>
                <p className="note" style={{ margin: "2px 0 8px" }}>{PART_NOTE[mid]}. {n} places · <Link to={`/measures/${mid}`} style={{ textDecoration: "underline" }}>ranking and gaps</Link></p>
                {m && <DiffBars m={m} values={data.values} ids={shown} byId={data.byId} onPick={(id) => nav(`/place/${id}`)} maxHeight={460} />}
              </div>
            );
          })}
        </div>
      </section>

      <section className="section panel panel-pad">
        <div className="toolbar" style={{ marginBottom: 4 }}>
          <h3 className="sub">Every line, every city, against Tel Aviv</h3>
          <span className="spacer" />
          <Segmented label="Lines" value={group} onChange={setGroup} options={[{ id: "all", label: "All 44" }, { id: "food", label: "Groceries" }, { id: "restaurant", label: "Eating out" }, { id: "clothes", label: "Clothes" }]} />
        </div>
        <p className="note">Each cell is a price {till ? "at the till" : "on the shelf"} as a multiple of Tel Aviv's: teal cheaper, plum dearer (capped at three times either way), dashed for no price. Hover for the tax on the line; click for its shop and date.</p>
        <div className="toolbar" style={{ margin: "8px 0 4px", fontSize: 12, color: "var(--color-ink-2)" }}>
          ⅓× <div className="ramp" style={{ width: 200 }} /> 3× <span className="muted">· Tel Aviv itself in blue</span>
        </div>
        <Heatmap skus={skus} rows={q.data.rows} ids={heatIds} byId={data.byId} till={till} onCell={(pid, s) => open({ place: pid, measure: `sku_${s}` })} />
      </section>

      <div className="grid-2 section" style={{ alignItems: "start" }}>
        <section className="panel panel-pad">
          <div className="toolbar" style={{ marginBottom: 6 }}>
            <h3 className="sub">One line across places</h3>
            <span className="spacer" />
            <select className="input" value={line} onChange={(e) => setParam("line", e.target.value)} aria-label="Basket line">
              {(["food", "restaurant", "clothes"] as const).map((g) => (
                <optgroup key={g} label={GROUP[g]}>{q.data.skus.filter((s) => s.group === g).map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}</optgroup>
              ))}
            </select>
          </div>
          <p className="note">Shelf prices in dollars at the locked rate.</p>
          {lm && lst ? <Swarm m={lm} st={lst} values={data.values} byId={data.byId} zones={data.meta.zones} onPick={(pid) => open({ place: pid, measure: lm.id })} /> : <p className="note">No prices.</p>}
          {lm && <Link className="btn sm" to={`/measures/${lm.id}`}>Ranking and gaps for this line</Link>}
        </section>
        <section className="panel panel-pad">
          <div className="toolbar" style={{ marginBottom: 6 }}>
            <h3 className="sub">One place's basket</h3>
            <span className="spacer" />
            <select className="input" value={place} onChange={(e) => setParam("place", e.target.value)} aria-label="Place">
              {[...data.places].sort((a, b) => a.name.localeCompare(b.name)).map((p) => <option key={p.id} value={p.id}>{p.name}{p.kind === "suburb" ? " (suburb)" : ""}</option>)}
            </select>
          </div>
          <PlaceBasket data={data} basket={q.data} id={place} />
        </section>
      </div>
    </div>
  );
}

/**
 * A place's 44 lines against Tel Aviv: shelf price, the tax on the line, the price at the till.
 *
 * @param props.data - Base data.
 * @param props.basket - Basket payload.
 * @param props.id - Place id.
 * @returns The part totals and the table.
 */
function PlaceBasket({ data, basket, id }: { data: Data; basket: BasketPayload; id: string }) {
  const open = useUi((s) => s.openEvidence);
  const row = basket.rows[id] ?? {}, base = basket.rows[BASE] ?? {};
  let g = "";
  return (
    <div>
      <div style={{ display: "flex", alignItems: "center", gap: 8, margin: "4px 0 8px" }}>
        <ZoneDot zone={data.byId[id]?.zone ?? ""} />
        <Link to={`/place/${id}`} style={{ fontWeight: 600 }}>{data.byId[id]?.name}</Link>
        <span className="note" style={{ margin: 0 }}>{basket.skus.filter((s) => row[s.id]?.v !== undefined).length} of 44 priced</span>
      </div>
      <div style={{ marginBottom: 6 }}><BasketParts data={data} id={id} /></div>
      <p className="note" style={{ margin: "0 0 8px" }}>Tax: {basketTaxWords(basket, id) || "no priced lines"}.</p>
      <div style={{ maxHeight: 560, overflowY: "auto" }}>
        <table className="tbl">
          <thead><tr><th className="l">Line</th><th>Per year</th><th>Shelf</th><th className="l">Tax</th><th>At the till</th><th>Tel Aviv</th><th>×</th></tr></thead>
          <tbody>
            {basket.skus.map((s) => {
              const e = row[s.id], b = base[s.id]?.p;
              const headRow = s.group !== g ? <tr key={`g-${s.group}`}><td colSpan={7} className="l" style={{ font: "600 12px var(--font-sans)", color: "var(--color-ink-2)", paddingTop: 14 }}>{GROUP[s.group]}</td></tr> : null;
              g = s.group;
              return [
                headRow,
                <tr key={s.id} onClick={() => open({ place: id, measure: `sku_${s.id}` })} style={{ cursor: "pointer" }}>
                  <td className="l" style={{ whiteSpace: "normal" }}>{s.name}<GradeMark entry={e} /><EstTag entry={e} /><ScopeTag entry={e} /></td>
                  <td className="muted">{s.qty}×</td>
                  <td>{e?.v === undefined ? <span className="gap" title={e?.g}>—</span> : e.l ? <>{money(e.l[0], e.l[1])} <span className="muted">{money(e.v, "USD")}</span></> : money(e.v, "USD")}</td>
                  <td className="l" style={{ fontSize: 12, color: e?.t && !e.t.i && e.t.r ? "var(--color-above)" : "var(--color-ink-2)" }}>{e?.t ? taxText(e.t) : ""}</td>
                  <td>{e?.p === undefined ? "" : money(e.p, "USD")}</td>
                  <td style={{ color: "var(--color-home-strong)" }}>{b === undefined ? "—" : money(b, "USD")}</td>
                  <td>{e?.p !== undefined && b ? nf(e.p / b, 2) : ""}</td>
                </tr>,
              ];
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
