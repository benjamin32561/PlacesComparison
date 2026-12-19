/**
 * The command palette (`/` or Ctrl+K): places, measures and pages in one list.
 */

import { useEffect, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router";

import { norm } from "../lib/data";
import { useData } from "../lib/useData";
import { useUi } from "../store/ui";
import { ZoneDot } from "./marks";

const PAGES = [
  ["/", "Board"], ["/map", "Map"], ["/measures", "Measures"], ["/relations", "Relations"], ["/compare", "Compare"],
  ["/money", "Money"], ["/basket", "Basket"], ["/lens", "Your lens"], ["/coverage", "Sources & coverage"], ["/methods", "Methods"],
] as const;

interface Hit {
  key: string;
  group: string;
  label: string;
  hint: string;
  to: string;
  zone?: string;
}

/**
 * The palette overlay.
 *
 * @returns The dialog when open, else nothing.
 */
export function CommandPalette() {
  const open = useUi((s) => s.paletteOpen);
  const setOpen = useUi((s) => s.setPalette);
  const { data } = useData();
  const nav = useNavigate();
  const [q, setQ] = useState("");
  const [sel, setSel] = useState(0);
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (open) {
      setQ("");
      setSel(0);
      setTimeout(() => input.current?.focus(), 0);
    }
  }, [open]);

  const hits = useMemo<Hit[]>(() => {
    if (!data) return [];
    const n = norm(q.trim());
    const places = data.places
      .map((p) => {
        const name = norm(p.name);
        const hay = norm(`${p.name} ${p.country} ${p.zone}`);
        const score = !n ? (p.kind === "city" ? 1 : 0) : name.startsWith(n) ? 3 : name.includes(n) ? 2 : hay.includes(n) ? 1 : 0;
        return { p, score: score + (p.kind === "city" ? 0.5 : 0) };
      })
      .filter((x) => x.score > (n ? 0.5 : 1))
      .sort((a, b) => b.score - a.score || a.p.name.localeCompare(b.p.name))
      .slice(0, n ? 10 : 6)
      .map(({ p }) => ({ key: p.id, group: "Places", label: p.name, hint: p.kind === "city" ? p.country : `suburb of ${data.byId[p.parent_id ?? ""]?.name ?? ""}`, to: `/place/${p.id}`, zone: p.zone }));
    const measures = n
      ? data.meta.measures.filter((m) => norm(`${m.label} ${m.theme}`).includes(n)).slice(0, 6).map((m) => ({ key: m.id, group: "Measures", label: m.label, hint: m.theme, to: `/measures/${m.id}` }))
      : [];
    const pages = PAGES.filter(([, l]) => !n || norm(l).includes(n)).slice(0, n ? 4 : 10).map(([to, l]) => ({ key: to, group: "Pages", label: l, hint: "", to }));
    return [...places, ...measures, ...pages];
  }, [data, q]);

  if (!open) return null;

  /**
   * Go to a hit and close.
   *
   * @param h - The hit.
   */
  const go = (h: Hit) => {
    nav(h.to);
    setOpen(false);
  };

  let lastGroup = "";
  return (
    <div className="palette-back" onMouseDown={(e) => e.target === e.currentTarget && setOpen(false)}>
      <div className="palette" role="dialog" aria-label="Find a place, measure or page">
        <input
          ref={input}
          value={q}
          placeholder="City, suburb, country or measure…"
          aria-label="Search"
          onChange={(e) => {
            setQ(e.target.value);
            setSel(0);
          }}
          onKeyDown={(e) => {
            if (e.key === "ArrowDown") {
              setSel((s) => Math.min(hits.length - 1, s + 1));
              e.preventDefault();
            } else if (e.key === "ArrowUp") {
              setSel((s) => Math.max(0, s - 1));
              e.preventDefault();
            } else if (e.key === "Enter" && hits[sel]) go(hits[sel]);
            else if (e.key === "Escape") setOpen(false);
          }}
        />
        <ul role="listbox">
          {hits.map((h, i) => {
            const head = h.group !== lastGroup ? <li key={`g-${h.group}`} className="grp" role="presentation">{h.group}</li> : null;
            lastGroup = h.group;
            return [
              head,
              <li key={h.key} role="option" aria-selected={i === sel} onMouseEnter={() => setSel(i)} onClick={() => go(h)}>
                {h.zone && <ZoneDot zone={h.zone} />}
                {h.label}
                <small>{h.hint}</small>
              </li>,
            ];
          })}
          {!hits.length && <li className="grp">Nothing matches “{q}”.</li>}
        </ul>
      </div>
    </div>
  );
}
