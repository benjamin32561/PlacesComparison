/**
 * The board: every place against Tel Aviv on the chosen measures, grouped by theme.
 */

import { Columns3, GitCompare } from "lucide-react";
import { memo, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router";

import type { Entry, Measure } from "../api/types";
import { DiffChip, EstTag, GradeMark, ScopeTag, Strip, ValueText, ZoneDot } from "../components/marks";
import { ErrorState, Loading, PageHead, Segmented } from "../components/ui";
import { BASE, byTheme, statsOf, type Stats } from "../lib/data";
import { fmt } from "../lib/format";
import { useData } from "../lib/useData";
import { useShallow } from "zustand/react/shallow";

import { useUi, type BoardMode, type EvidenceRef } from "../store/ui";

/**
 * The board page.
 *
 * @returns The page.
 */
export default function Board() {
  const { data, error } = useData();
  const ui = useUi(
    useShallow((s) => ({
      columns: s.columns, sort: s.sort, mode: s.mode, filters: s.filters, pins: s.pins, evidence: s.evidence,
      setSort: s.setSort, setMode: s.setMode, setFilters: s.setFilters, togglePin: s.togglePin, openEvidence: s.openEvidence,
    })),
  );
  const nav = useNavigate();
  const [picker, setPicker] = useState(false);

  const cols = useMemo<Measure[]>(() => {
    if (!data) return [];
    const ids = ui.columns ?? data.headline.map((m) => m.id);
    return ids.map((id) => data.measure[id]).filter(Boolean);
  }, [data, ui.columns]);

  const stats = useMemo(() => {
    const out: Record<string, Stats | null> = {};
    if (!data) return out;
    const cityIds = data.places.filter((p) => p.kind === "city").map((p) => p.id);
    for (const m of cols) out[m.id] = statsOf(data.values, m, cityIds);
    return out;
  }, [data, cols]);

  const rows = useMemo(() => {
    if (!data) return [];
    const list = data.visible.filter((p) => p.id !== BASE);
    const s = ui.sort;
    if (s && data.measure[s.id]) {
      list.sort((a, b) => {
        const va = data.values[a.id]?.[s.id]?.v, vb = data.values[b.id]?.[s.id]?.v;
        if (va === undefined && vb === undefined) return a.name.localeCompare(b.name);
        if (va === undefined) return 1;
        if (vb === undefined) return -1;
        return s.desc ? vb - va : va - vb;
      });
    } else {
      const zi = (z: string) => data.meta.zones.indexOf(z);
      list.sort((a, b) => zi(a.zone) - zi(b.zone) || a.country.localeCompare(b.country) || a.name.localeCompare(b.name));
    }
    return list;
  }, [data, ui.sort]);

  if (error) return <ErrorState error={error} />;
  if (!data) return <Loading rows={14} />;

  const groups: { theme: string; span: number }[] = [];
  for (const m of cols) {
    const last = groups[groups.length - 1];
    if (last && last.theme === m.theme) last.span++;
    else groups.push({ theme: m.theme, span: 1 });
  }
  const base = data.values[BASE];
  const sortedBy = ui.sort ? data.measure[ui.sort.id] : undefined;

  /**
   * Cycle a column's sort: highest first, lowest first, off.
   *
   * @param id - Measure id.
   */
  const cycleSort = (id: string) => {
    const s = ui.sort;
    if (!s || s.id !== id) ui.setSort({ id, desc: true });
    else if (s.desc) ui.setSort({ id, desc: false });
    else ui.setSort(null);
  };

  const shownIds = rows.map((p) => p.id);
  const median = (m: Measure) => statsOf(data.values, m, shownIds)?.median;

  return (
    <div className="pagepad" style={{ maxWidth: "none" }}>
      <PageHead
        title="Board"
        lede={
          <>
            {rows.length} {ui.filters.kind === "all" ? "places" : ui.filters.kind === "city" ? "cities" : "suburbs"} against Tel Aviv
            {sortedBy ? `, sorted by ${sortedBy.label.toLowerCase()}, ${ui.sort?.desc ? "highest" : "lowest"} first` : ", by zone"}. Click a value for its source.{" "}
            <span className="scope" style={{ marginLeft: 0 }}>nat</span> marks one figure for a whole country (the same number for every place there);{" "}
            <span className="scope shared" style={{ marginLeft: 0 }}>shared</span> the same figure for several places;{" "}
            <span className="est" style={{ marginLeft: 0 }}>est</span> an estimate.
          </>
        }
        actions={
          <>
            <input className="input" style={{ width: 200 }} placeholder="Filter places" value={ui.filters.query} onChange={(e) => ui.setFilters({ query: e.target.value })} aria-label="Filter places" />
            <Segmented
              label="Board mode"
              value={ui.mode}
              onChange={ui.setMode}
              options={[
                { id: "values", label: "Values" },
                { id: "diff", label: "Against Tel Aviv", title: "Add the difference against Tel Aviv" },
                { id: "strips", label: "Strips", title: "Show where each value sits among all cities" },
              ]}
            />
            <button type="button" className="btn" onClick={() => setPicker((p) => !p)} aria-expanded={picker}>
              <Columns3 size={15} aria-hidden="true" />
              Columns
            </button>
            <button type="button" className="btn primary" disabled={!ui.pins.length} onClick={() => nav("/compare")}>
              <GitCompare size={15} aria-hidden="true" />
              Compare {ui.pins.length || ""} {ui.pins.length === 1 ? "place" : "places"}
            </button>
          </>
        }
      />
      {picker && <ColumnPicker selected={cols.map((c) => c.id)} onDone={() => setPicker(false)} />}
      <div className="tablewrap" style={{ maxHeight: "calc(100vh - 150px)" }}>
        <table className="tbl">
          <thead>
            <tr>
              <th className="place grp" colSpan={2} />
              {groups.map((g) => (
                <th key={g.theme} className="grp" colSpan={g.span}>{g.theme}</th>
              ))}
            </tr>
            <tr>
              <th className="place" style={{ top: 31 }} />
              <th className="l place" style={{ top: 31, left: 30 }}>Place</th>
              {cols.map((m) => (
                <th key={m.id} style={{ top: 31 }} className={`sortable${ui.sort?.id === m.id ? " sorted" : ""}`} onClick={() => cycleSort(m.id)} title={m.description} aria-sort={ui.sort?.id === m.id ? (ui.sort.desc ? "descending" : "ascending") : "none"}>
                  {m.label}
                  {ui.sort?.id === m.id ? (ui.sort.desc ? " ↓" : " ↑") : ""}
                  <small>{m.unit}</small>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <BoardRow
              id={BASE} name="Tel Aviv" sub="home" zone="Israel" home cols={cols} row={base} base={base} stats={stats} mode={ui.mode}
              open={openFor(ui.evidence, BASE)} onOpen={ui.openEvidence}
            />
            <tr>
              <td className="chk" />
              <td className="place"><span className="pl muted">Median of the {rows.length} shown</span></td>
              {cols.map((m) => {
                const v = median(m);
                return <td key={m.id} className="muted">{v === undefined ? "—" : fmt(m.kind, v)}</td>;
              })}
            </tr>
            {rows.map((p) => (
              <BoardRow
                key={p.id} id={p.id} name={p.name} zone={p.zone} cols={cols} row={data.values[p.id]} base={base} stats={stats} mode={ui.mode}
                sub={p.kind === "city" ? p.country : `suburb of ${data.byId[p.parent_id ?? ""]?.name ?? ""}`}
                pinned={ui.pins.includes(p.id)} onPin={ui.togglePin} open={openFor(ui.evidence, p.id)} onOpen={ui.openEvidence}
              />
            ))}
          </tbody>
        </table>
        {!rows.length && <div className="state">No place matches these filters. Clear the search or show every zone.</div>}
      </div>
    </div>
  );
}

/**
 * The measure whose evidence is open in a row, so only that row re-renders when the sheet moves.
 *
 * @param ev - The open evidence.
 * @param id - The row's place.
 * @returns The open measure id in this row, if any.
 */
function openFor(ev: EvidenceRef | null, id: string): string | undefined {
  return ev && ev.place === id ? ev.measure : undefined;
}

/** Props of {@link BoardRow}. */
interface BoardRowProps {
  id: string;
  name: string;
  sub: string;
  zone: string;
  home?: boolean;
  cols: Measure[];
  row: Record<string, Entry> | undefined;
  base: Record<string, Entry> | undefined;
  stats: Record<string, Stats | null>;
  mode: BoardMode;
  pinned?: boolean;
  onPin?: (id: string) => void;
  open: string | undefined;
  onOpen: (ref: EvidenceRef) => void;
}

/**
 * One board row: the place and a cell per measure. Memoised; a board holds thousands of cells.
 *
 * @param props - See {@link BoardRowProps}.
 * @returns The row.
 */
const BoardRow = memo(function BoardRow({ id, name, sub, zone, home = false, cols, row, base, stats, mode, pinned = false, onPin, open, onOpen }: BoardRowProps) {
  return (
    <tr className={home ? "home" : pinned ? "picked" : ""}>
      <td className="chk">
        {!home && onPin && <input type="checkbox" checked={pinned} onChange={() => onPin(id)} aria-label={`Select ${name} for compare`} />}
      </td>
      <td className="place">
        <Link to={`/place/${id}`} className="pl">
          <ZoneDot zone={zone} />
          <b>{name}</b>
          <small>{sub}</small>
        </Link>
      </td>
      {cols.map((m) => {
        const e = row?.[m.id];
        return (
          <td key={m.id} className={`cell${open === m.id ? " open" : ""}`} onClick={() => onOpen({ place: id, measure: m.id })}>
            <span className="cv">
              <ValueText m={m} entry={e} />
              <GradeMark entry={e} />
              <EstTag entry={e} />
              <ScopeTag entry={e} />
              {mode === "diff" && !home && <DiffChip m={m} v={e?.v} base={base?.[m.id]?.v} />}
            </span>
            {mode === "strips" && <Strip st={stats[m.id]} value={e?.v} width={92} height={12} color={home ? "var(--color-home)" : undefined} />}
          </td>
        );
      })}
    </tr>
  );
});

/**
 * Choose the board's columns by theme.
 *
 * @param props.selected - Selected measure ids, in order.
 * @param props.onDone - Close the picker.
 * @returns The picker panel.
 */
function ColumnPicker({ selected, onDone }: { selected: string[]; onDone: () => void }) {
  const { data } = useData();
  const setColumns = useUi((s) => s.setColumns);
  const [sel, setSel] = useState<string[]>(selected);
  if (!data) return null;
  const toggle = (id: string) => setSel((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]));
  /**
   * Keep the chosen columns in catalog order.
   */
  const apply = () => {
    const order = data.meta.measures.map((m) => m.id);
    setColumns(order.filter((id) => sel.includes(id)));
    onDone();
  };
  return (
    <div className="panel panel-pad" style={{ marginBottom: 14 }}>
      <div className="toolbar" style={{ marginBottom: 10 }}>
        <h3 className="sub">Columns</h3>
        <span className="note" style={{ margin: 0 }}>{sel.length} chosen</span>
        <span className="spacer" />
        <button type="button" className="btn sm" onClick={() => setSel(data.headline.map((m) => m.id))}>Headline set</button>
        <button type="button" className="btn sm" onClick={() => setSel([])}>Clear</button>
        <button type="button" className="btn sm primary" onClick={apply}>Show these columns</button>
      </div>
      <div style={{ columns: "4 220px", columnGap: 24 }}>
        {byTheme(data.meta.measures, data.meta.themes).map(([theme, ms]) => (
          <div key={theme} style={{ breakInside: "avoid", marginBottom: 12 }}>
            <div style={{ font: "600 12px var(--font-sans)", color: "var(--color-ink-2)", marginBottom: 4 }}>{theme}</div>
            {ms.map((m) => (
              <label key={m.id} className="zf" style={{ padding: "2px 0" }}>
                <input type="checkbox" checked={sel.includes(m.id)} onChange={() => toggle(m.id)} />
                {m.label}
              </label>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}
