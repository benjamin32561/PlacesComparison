/**
 * The app shell: sidebar (brand, find, navigation, filters, data status), the page, and the evidence sheet column.
 */

import { BarChart3, BookOpen, Columns3, ListChecks, Map as MapIcon, ScatterChart, Search, ShoppingBasket, SlidersHorizontal, Table2, Wallet } from "lucide-react";
import { useEffect, useMemo } from "react";
import { NavLink, Outlet, useLocation } from "react-router";

import { useHealth } from "../api/queries";
import { ZONE_COLOR } from "../lib/data";
import { readableDate } from "../lib/format";
import { useData } from "../lib/useData";
import { useUi } from "../store/ui";
import { CommandPalette } from "./CommandPalette";
import { EvidenceSheet } from "./EvidenceSheet";
import { SalarySection } from "./SalaryInput";
import { Segmented } from "./ui";

const NAV = [
  { to: "/", label: "Board", icon: Table2, end: true },
  { to: "/map", label: "Map", icon: MapIcon },
  { to: "/measures", label: "Measures", icon: BarChart3 },
  { to: "/relations", label: "Relations", icon: ScatterChart },
  { to: "/compare", label: "Compare", icon: Columns3 },
  { to: "/money", label: "Money", icon: Wallet },
  { to: "/basket", label: "Basket", icon: ShoppingBasket },
  { to: "/lens", label: "Your lens", icon: SlidersHorizontal },
  { to: "/coverage", label: "Sources & coverage", icon: ListChecks },
  { to: "/methods", label: "Methods", icon: BookOpen },
];

/**
 * The shell around every page.
 *
 * @returns Sidebar, page outlet, evidence sheet and command palette.
 */
export function Shell() {
  const { data } = useData();
  const health = useHealth();
  const filters = useUi((s) => s.filters);
  const setFilters = useUi((s) => s.setFilters);
  const pins = useUi((s) => s.pins);
  const evidence = useUi((s) => s.evidence);
  const openEvidence = useUi((s) => s.openEvidence);
  const setPalette = useUi((s) => s.setPalette);
  const diffAs = useUi((s) => s.diffAs);
  const setDiffAs = useUi((s) => s.setDiffAs);
  const hideWeak = useUi((s) => s.hideWeak);
  const setHideWeak = useUi((s) => s.setHideWeak);
  const loc = useLocation();

  useEffect(() => {
    /**
     * `/` or Ctrl/Cmd+K opens the palette; Escape closes the evidence sheet.
     *
     * @param e - Key event.
     */
    const onKey = (e: KeyboardEvent) => {
      const typing = /INPUT|TEXTAREA|SELECT/.test((document.activeElement as HTMLElement | null)?.tagName ?? "");
      if ((e.key === "/" && !typing) || (e.key.toLowerCase() === "k" && (e.ctrlKey || e.metaKey))) {
        e.preventDefault();
        setPalette(true);
      } else if (e.key === "Escape" && !useUi.getState().paletteOpen) {
        openEvidence(null);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [setPalette, openEvidence]);

  useEffect(() => {
    document.querySelector("main.page")?.scrollTo({ top: 0 });
  }, [loc.pathname]);

  const zoneCounts = useMemo(() => {
    const c: Record<string, number> = {};
    for (const p of data?.places ?? []) if (filters.kind === "all" || p.kind === filters.kind) c[p.zone] = (c[p.zone] ?? 0) + 1;
    return c;
  }, [data, filters.kind]);

  /**
   * Toggle one zone in the filter; an empty list means every zone.
   *
   * @param z - Zone.
   */
  const toggleZone = (z: string) => {
    const all = data?.meta.zones ?? [];
    const cur = filters.zones.length ? filters.zones : all;
    const next = cur.includes(z) ? cur.filter((x) => x !== z) : [...cur, z];
    setFilters({ zones: next.length === all.length ? [] : next });
  };

  return (
    <div className="shell">
      <aside className="side" aria-label="Navigation and filters">
        <div className="side-top">
          <NavLink to="/" className="brand" aria-label="Places, the board">
            <span className="brand-mark" aria-hidden="true">P</span>
            <span className="brand-word">Places</span>
            <small>measured from Tel Aviv</small>
          </NavLink>
          <button type="button" className="find" onClick={() => setPalette(true)}>
            <Search size={15} aria-hidden="true" />
            <span>Find a place or measure</span>
            <kbd>/</kbd>
          </button>
          <nav className="nav">
            {NAV.map(({ to, label, icon: Icon, end }) => (
              <NavLink key={to} to={to} end={end} title={label}>
                <Icon size={16} aria-hidden="true" />
                <span className="label">{label}</span>
                {to === "/compare" && pins.length > 0 && <span className="count">{pins.length}</span>}
              </NavLink>
            ))}
          </nav>
        </div>
        <div className="side-scroll">
          <h4>Show</h4>
          <div className="label" style={{ padding: "0 8px" }}>
            <Segmented
              label="Rows"
              value={filters.kind}
              onChange={(kind) => setFilters({ kind })}
              options={[
                { id: "city", label: "Cities" },
                { id: "suburb", label: "Suburbs" },
                { id: "all", label: "All" },
              ]}
            />
          </div>
          <h4>Differences from Tel Aviv</h4>
          <div className="label" style={{ padding: "0 8px" }}>
            <Segmented
              label="Differences from Tel Aviv"
              value={diffAs}
              onChange={setDiffAs}
              options={[
                { id: "amount", label: "Amount", title: "In each measure's own units: $, points, per 100k" },
                { id: "percent", label: "Percent", title: "As a percentage of Tel Aviv's value" },
              ]}
            />
          </div>
          <SalarySection />
          <h4>Evidence</h4>
          <label className="zf" title="Treat every value whose evidence is weak (an estimate, or a single venue) as a gap, on every page">
            <input type="checkbox" checked={hideWeak} onChange={(e) => setHideWeak(e.target.checked)} />
            Hide weak evidence
          </label>
          <h4>Zones</h4>
          {(data?.meta.zones ?? []).map((z) => (
            <label key={z} className="zf">
              <input type="checkbox" checked={!filters.zones.length || filters.zones.includes(z)} onChange={() => toggleZone(z)} />
              <span className="zdot" style={{ background: ZONE_COLOR[z] }} aria-hidden="true" />
              {z}
              <em>{zoneCounts[z] ?? 0}</em>
            </label>
          ))}
          {filters.zones.length > 0 && (
            <button type="button" className="btn quiet sm" style={{ margin: "6px 4px" }} onClick={() => setFilters({ zones: [] })}>
              Show every zone
            </button>
          )}
        </div>
        <div className="side-foot">
          <span className={`dot-ok${health.isError ? " dot-off" : ""}`} aria-hidden="true" />
          {health.isError ? "Data server offline" : health.data ? `Data read ${readableDate(health.data.built.slice(0, 10))}` : "Connecting…"}
        </div>
      </aside>
      <main className="page" id="main">
        <Outlet />
      </main>
      {evidence && <EvidenceSheet key={`${evidence.place}:${evidence.measure ?? evidence.path?.join(".")}`} evidence={evidence} />}
      <CommandPalette />
    </div>
  );
}
