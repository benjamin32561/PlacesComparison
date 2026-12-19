/**
 * Generic controls and states: segmented control, page header, loading and error states, tooltip.
 */

import { useEffect, useState, type ReactNode } from "react";
import { createPortal } from "react-dom";

import { ApiError } from "../api/client";

/**
 * A segmented choice. The selected segment is white with a ring, not blue.
 *
 * @param props.value - Selected option id.
 * @param props.options - Options in order.
 * @param props.onChange - Called with the chosen id.
 * @param props.label - Accessible name of the group.
 * @returns The control.
 */
export function Segmented<T extends string>({ value, options, onChange, label }: { value: T; options: { id: T; label: string; title?: string }[]; onChange: (id: T) => void; label: string }) {
  return (
    <div className="seg" role="group" aria-label={label}>
      {options.map((o) => (
        <button key={o.id} type="button" aria-pressed={o.id === value} title={o.title} onClick={() => onChange(o.id)}>
          {o.label}
        </button>
      ))}
    </div>
  );
}

/**
 * A page header: optional crumbs, the title, a lede and actions.
 *
 * @param props.title - Page title.
 * @param props.lede - One or two sentences under it.
 * @param props.crumbs - Breadcrumb content.
 * @param props.actions - Controls on the right.
 * @returns The header.
 */
export function PageHead({ title, lede, crumbs, actions }: { title: ReactNode; lede?: ReactNode; crumbs?: ReactNode; actions?: ReactNode }) {
  return (
    <header className="pagehead">
      <div>
        {crumbs && <div className="crumbs">{crumbs}</div>}
        <h1>{title}</h1>
        {lede && <p>{lede}</p>}
      </div>
      {actions && <div className="toolbar">{actions}</div>}
    </header>
  );
}

/**
 * Skeleton rows while data loads.
 *
 * @param props.rows - How many rows.
 * @returns The skeleton.
 */
export function Loading({ rows = 8 }: { rows?: number }) {
  return (
    <div className="pagepad" aria-busy="true" aria-label="Loading">
      <div className="skel" style={{ height: 28, width: 280, marginBottom: 14 }} />
      <div className="skel" style={{ height: 14, width: 520, marginBottom: 26 }} />
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="skel" style={{ height: 22, marginBottom: 8, opacity: 1 - i * 0.08 }} />
      ))}
    </div>
  );
}

/**
 * An error state. When the API is unreachable it says how to start it.
 *
 * @param props.error - The error.
 * @returns The message.
 */
export function ErrorState({ error }: { error: Error }) {
  const offline = error instanceof ApiError && error.status === 0;
  return (
    <div className="state err" role="alert">
      <h2>{offline ? "The data server is not running" : "Something went wrong"}</h2>
      {offline ? (
        <p>
          Start it from the PlacesComparison folder with <code>python dev.py</code>, then reload this page.
        </p>
      ) : (
        <p>{error.message}</p>
      )}
    </div>
  );
}

/** Tooltip content and position. */
export interface TipState {
  x: number;
  y: number;
  content: ReactNode;
}

/**
 * A floating tooltip that follows the pointer and stays inside the window.
 *
 * @param props.tip - What to show, or null.
 * @returns The tooltip portal.
 */
export function Tip({ tip }: { tip: TipState | null }) {
  const [box, setBox] = useState<HTMLDivElement | null>(null);
  const [pos, setPos] = useState({ left: 0, top: 0 });
  useEffect(() => {
    if (!tip || !box) return;
    const r = box.getBoundingClientRect();
    let left = tip.x + 14;
    let top = tip.y + 14;
    if (left + r.width > window.innerWidth - 8) left = tip.x - r.width - 14;
    if (top + r.height > window.innerHeight - 8) top = tip.y - r.height - 14;
    setPos({ left, top });
  }, [tip, box]);
  if (!tip) return null;
  return createPortal(
    <div ref={setBox} className="tip" style={pos} role="tooltip">
      {tip.content}
    </div>,
    document.body,
  );
}
