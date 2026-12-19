/**
 * Money at the chosen salary for every place: where it goes, what is left, and the table.
 *
 * Every part (income tax, forced savings, health, renter levy, basket tax, rent, and the spending parts groceries, eating
 * out and clothes) can be switched on or off by clicking its coloured box; "left" is then the salary minus the parts
 * switched on, in the chart, the sort, the figures and the table. The spending parts start switched off.
 */

import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router";

import { useMoney } from "../api/queries";
import type { MoneyRow } from "../api/types";
import { DEFAULT_OFF, LEFT_COLOR, PARTS, StackedMoney, type Part, type PartKey } from "../charts/MoneyCharts";
import { ZoneDot } from "../components/marks";
import { ErrorState, Loading, PageHead, Segmented } from "../components/ui";
import { BASE } from "../lib/data";
import { money } from "../lib/format";
import { useData } from "../lib/useData";

type SortKey = "left" | "A" | "rent" | "health" | "D";

const OFF_KEY = "places.money.off";

/**
 * The parts switched off, kept in the browser between visits. A first visit starts with {@link DEFAULT_OFF} (the
 * spending parts) switched off.
 *
 * @returns The set of parts switched off, a toggle for one part, a reset to the default, and whether the set differs from the default.
 */
function useOffParts(): [Set<PartKey>, (k: PartKey) => void, () => void, boolean] {
  const [off, setOff] = useState<Set<PartKey>>(() => {
    try {
      const saved = localStorage.getItem(OFF_KEY);
      if (saved === null) return new Set(DEFAULT_OFF);
      const keys = JSON.parse(saved) as string[];
      return new Set(keys.filter((k): k is PartKey => PARTS.some((p) => p.key === k)));
    } catch {
      return new Set(DEFAULT_OFF);
    }
  });
  useEffect(() => {
    localStorage.setItem(OFF_KEY, JSON.stringify([...off]));
  }, [off]);
  const toggle = (k: PartKey) => setOff((s) => {
    const n = new Set(s);
    if (n.has(k)) n.delete(k);
    else n.add(k);
    return n;
  });
  const changed = off.size !== DEFAULT_OFF.length || DEFAULT_OFF.some((k) => !off.has(k));
  return [off, toggle, () => setOff(new Set(DEFAULT_OFF)), changed];
}

/**
 * A place's money counted over the chosen parts: "left" subtracts only those, and only their gaps count as missing.
 * The API lists the gaps of the law's parts; a switched-on spending part with no value is added here.
 *
 * @param row - The place's money from the API.
 * @param on - The parts switched on.
 * @returns The row as shown.
 */
function counted(row: MoneyRow, on: Part[]): MoneyRow {
  const spent = on.reduce((s, p) => s + (row.parts[p.key] ?? 0), 0);
  const noSpending = on.filter((p) => p.spending && row.parts[p.key] === null).map((p) => p.key);
  return { ...row, left: row.gross - spent, missing: [...row.missing.filter((k) => on.some((p) => p.key === k)), ...noSpending] };
}

/**
 * The money page.
 *
 * @returns The page.
 */
export default function Money() {
  const { data, error } = useData();
  const q = useMoney();
  const nav = useNavigate();
  const [sort, setSort] = useState<SortKey>("left");
  const [limit, setLimit] = useState<"40" | "all">("40");
  const [partial, setPartial] = useState(false);
  const [off, toggle, reset, changed] = useOffParts();
  const on = useMemo(() => PARTS.filter((p) => !off.has(p.key)), [off]);
  const rows = useMemo(() => {
    if (!q.data) return null;
    return Object.fromEntries(Object.entries(q.data).map(([id, r]) => [id, counted(r, on)])) as Record<string, MoneyRow>;
  }, [q.data, on]);
  const ids = useMemo(() => {
    if (!data || !rows) return [];
    const key = (id: string) => (sort === "left" ? rows[id].left : rows[id].parts[sort] ?? -Infinity);
    return data.visible
      .filter((p) => rows[p.id] && p.id !== BASE && (partial || !rows[p.id].missing.length))
      .map((p) => p.id)
      .sort((a, b) => key(b) - key(a));
  }, [data, rows, sort, partial]);
  if (error || q.error) return <ErrorState error={(error ?? q.error) as Error} />;
  if (!data || !rows) return <Loading />;
  const shown = [BASE, ...(limit === "40" ? ids.slice(0, 40) : ids)];
  const lefts = ids.map((id) => rows[id].left).sort((a, b) => a - b);
  const med = lefts[Math.floor(lefts.length / 2)];
  const incomplete = data.visible.filter((p) => p.id !== BASE && rows[p.id]?.missing.length).length;
  const counting = off.size === 0 ? "every part" : on.length ? on.map((p) => p.label).join(", ") : "nothing";
  const spendingOn = on.some((p) => p.spending);
  const gross = money(data.salary, "USD", 0);
  return (
    <div className="pagepad">
      <PageHead
        title={`A year at ${gross} gross`}
        lede={`What the law takes (income tax A, forced savings B, renter levy E, basket tax D, health bills) and what the 45 m² class flat costs for a year, out of ${gross}. Change the salary in the sidebar. Click a coloured box to leave that part out or put it back; what is left counts only the parts switched on. Groceries, eating out and clothes (a year of that part of the basket, at the till) start switched off; switch them on to take them out as well. What is left is not a cost of living: transport and everything else are their own pages.`}
        actions={
          <div style={{ display: "flex", gap: 22 }}>
            <Stat k="Tel Aviv left" v={money(rows[BASE].left, "USD", 0)} home />
            <Stat k={partial ? "Median left" : "Median left, complete places"} v={money(med ?? 0, "USD", 0)} />
            <Stat k="Range" v={`${money(lefts[0] ?? 0, "USD", 0)} – ${money(lefts[lefts.length - 1] ?? 0, "USD", 0)}`} />
          </div>
        }
      />
      <section className="panel panel-pad">
        <div className="toolbar" style={{ marginBottom: 10 }}>
          <h3 className="sub">Where it goes</h3>
          <span className="spacer" />
          <Segmented label="Sort by" value={sort} onChange={setSort} options={[{ id: "left", label: "Most left" }, { id: "A", label: "Tax A" }, { id: "rent", label: "Rent" }, { id: "health", label: "Health" }, { id: "D", label: "Basket tax" }]} />
          <Segmented label="How many" value={limit} onChange={setLimit} options={[{ id: "40", label: "Top 40" }, { id: "all", label: `All ${ids.length}` }]} />
          <Segmented label="Places with a missing part" value={partial ? "with" : "without"} onChange={(v) => setPartial(v === "with")} options={[{ id: "without", label: "Every part known" }, { id: "with", label: `Also ${incomplete} with a gap`, title: "Their \"left\" subtracts only the parts that have a value" }]} />
        </div>
        <div className="legend" role="group" aria-label="Parts to count" style={{ marginBottom: 10 }}>
          {PARTS.map((p) => {
            const isOn = !off.has(p.key);
            return (
              <button key={p.key} type="button" className={`legend-toggle${isOn ? "" : " off"}`} aria-pressed={isOn} onClick={() => toggle(p.key)}
                title={isOn ? `Leave out ${p.label}` : `Count ${p.label}`}>
                <i style={{ background: isOn ? p.color : "transparent", borderColor: p.color }} />{p.label}
              </button>
            );
          })}
          <span><i style={{ width: 10, height: 10, borderRadius: 2, background: LEFT_COLOR, display: "inline-block", border: "1px solid var(--color-rule)" }} />Left</span>
          {changed && <button type="button" className="linkish" onClick={reset}>Reset the parts</button>}
        </div>
        <p className="note" style={{ marginTop: 0 }}>Counting: {counting}.{!spendingOn && " Groceries, eating out and clothes are left out until you switch them on."}</p>
        <StackedMoney gross={data.salary} rows={rows} ids={shown} byId={data.byId} parts={on} onPick={(id) => nav(`/place/${id}`)} />
        {partial ? (
          <p className="note">* A part has no value (named in the tooltip); that place's "left" subtracts only the parts that have one, so it reads high.</p>
        ) : (
          incomplete > 0 && <p className="note">{incomplete} places with a counted part that has no value are left out; show them with “Also {incomplete} with a gap”.</p>
        )}
      </section>
      <section className="section">
        <header><div><h2 className="sec">The table</h2><p className="note">Every place, dollars a year, most left first; a star marks a place with a counted part that has no value. Parts left out are greyed and not subtracted. Click a place for its page.</p></div></header>
        <div className="tablewrap" style={{ maxHeight: 640 }}>
          <table className="tbl">
            <thead>
              <tr>
                <th className="l place">Place</th>
                {PARTS.map((p) => <th key={p.key} className={off.has(p.key) ? "muted" : ""}>{p.label}</th>)}
                <th>Left</th>
              </tr>
            </thead>
            <tbody>
              {[BASE, ...data.visible.filter((p) => p.id !== BASE && rows[p.id]).map((p) => p.id).sort((a, b) => rows[b].left - rows[a].left)].map((id) => <MoneyLine key={id} id={id} row={rows[id]} name={data.byId[id].name} zone={data.byId[id].zone} off={off} />)}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

/**
 * A labelled figure in the header.
 *
 * @param props.k - Label.
 * @param props.v - Value.
 * @param props.home - Colour as Tel Aviv.
 * @returns The figure.
 */
function Stat({ k, v, home = false }: { k: string; v: string; home?: boolean }) {
  return (
    <div>
      <div className="muted" style={{ fontSize: 12 }}>{k}</div>
      <div style={{ font: "500 17px var(--font-sans)", color: home ? "var(--color-home-strong)" : undefined }}>{v}</div>
    </div>
  );
}

/**
 * One table row.
 *
 * @param props.id - Place id.
 * @param props.row - Its money, counted over the parts switched on.
 * @param props.name - Place name.
 * @param props.zone - Zone.
 * @param props.off - The parts switched off (shown greyed).
 * @returns The row.
 */
function MoneyLine({ id, row, name, zone, off }: { id: string; row: MoneyRow; name: string; zone: string; off: Set<PartKey> }) {
  return (
    <tr className={id === BASE ? "home" : ""}>
      <td className="place"><Link to={`/place/${id}`} className="pl"><ZoneDot zone={zone} /><b>{name}</b></Link></td>
      {PARTS.map((p) => <td key={p.key} className={off.has(p.key) ? "muted" : ""}>{row.parts[p.key] === null ? <span className="gap">—</span> : money(row.parts[p.key]!, "USD", 0)}</td>)}
      <td><b>{money(row.left, "USD", 0)}</b>{row.missing.length > 0 && <span className="muted"> *</span>}</td>
    </tr>
  );
}
