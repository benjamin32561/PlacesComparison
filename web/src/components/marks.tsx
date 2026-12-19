/**
 * The small marks of the design system: strip, difference chip, evidence-grade mark, est tag, zone dot, a measure value.
 */

import { memo } from "react";

import { useMeta, usePlaces } from "../api/queries";
import type { Entry, Measure } from "../api/types";
import { useWidth } from "../charts/hooks";
import { BASE, gradeText, isTagged, ZONE_COLOR, type Stats } from "../lib/data";
import { diffOf, fmt, money } from "../lib/format";
import { useData } from "../lib/useData";
import { useUi } from "../store/ui";

/** Props of {@link Strip}. */
export interface StripProps {
  /** Statistics of the measure over the reference set. */
  st: Stats | null;
  /** The place's value, if any. */
  value?: number;
  /** Width in px. */
  width?: number;
  /** Height in px. */
  height?: number;
  /** Dot colour (ink by default). */
  color?: string;
  /** Extra coloured dots (for compare). */
  dots?: { v: number; color: string; label: string }[];
}

/**
 * Where a place sits among all cities: faint ticks for every city, a blue tick for Tel Aviv, a dot for the place.
 * The ticks are one path, so a board of thousands of strips stays light.
 *
 * @param props - See {@link StripProps}.
 * @returns An SVG.
 */
export const Strip = memo(function Strip({ st, value, width = 120, height = 16, color, dots = [] }: StripProps) {
  if (!st) return <svg className="strip" width={width} height={height} aria-hidden="true" />;
  const vals = [value, st.base, ...dots.map((d) => d.v)].filter((x): x is number => x !== undefined);
  const lo = Math.min(st.lo, ...vals);
  const hi = Math.max(st.hi, ...vals);
  const x = (t: number) => 3 + ((Math.min(Math.max(t, lo), hi) - lo) / (hi - lo || 1)) * (width - 6);
  const step = Math.max(1, Math.floor(st.pts.length / Math.min(90, width / 2.5)));
  const mid = height / 2;
  let ticks = "";
  for (let i = 0; i < st.pts.length; i += step) ticks += `M${x(st.pts[i].v).toFixed(1)} ${mid - 4}V${mid + 4}`;
  return (
    <svg className="strip" width={width} height={height} viewBox={`0 0 ${width} ${height}`} role="img" aria-label="Position among all cities">
      <line className="ax" x1={0} x2={width} y1={mid} y2={mid} />
      <path className="tk" d={ticks} />
      {st.base !== undefined && <line className="hm" x1={x(st.base)} x2={x(st.base)} y1={1} y2={height - 1} />}
      {dots.map((d) => (
        <circle key={d.label} className="me" cx={x(d.v)} cy={mid} r={Math.min(4.5, height / 3)} fill={d.color}>
          <title>{d.label}</title>
        </circle>
      ))}
      {value !== undefined && <circle className="me" cx={x(value)} cy={mid} r={Math.min(4, height / 3.4)} fill={color ?? "var(--color-ink)"} />}
    </svg>
  );
});

/**
 * A strip that fills its container's width.
 *
 * @param props - As for {@link Strip}, without the width.
 * @returns The strip in a full-width wrapper.
 */
export function FitStrip(props: Omit<StripProps, "width">) {
  const { ref, width } = useWidth(240, 80);
  return (
    <div ref={ref} style={{ minWidth: 0 }}>
      <Strip {...props} width={width} />
    </div>
  );
}

/**
 * The difference against Tel Aviv as a chip with a sign; teal below, plum above, grey when equal.
 *
 * @param props.m - The measure.
 * @param props.v - The place's value.
 * @param props.base - Tel Aviv's value.
 * @param props.long - Append "against Tel Aviv".
 * @returns The chip, or nothing when either value is missing.
 */
export function DiffChip({ m, v, base, long = false }: { m: Measure; v?: number; base?: number; long?: boolean }) {
  const asPct = useUi((s) => s.diffAs) === "percent";
  const d = diffOf(m, v, base, asPct);
  if (!d) return null;
  return (
    <span className={`diff ${d.dir}`} title={d.dir === "same" ? "About the same as Tel Aviv" : `${d.dir === "below" ? "Below" : "Above"} Tel Aviv`}>
      {d.text}
      {long && d.dir !== "same" ? ` ${d.dir} Tel Aviv` : ""}
    </span>
  );
}

/**
 * The `est` tag for a tagged estimate. A suburb's figure taken from its nearest city names that city.
 *
 * @param props.entry - The value entry.
 * @returns The tag, or nothing for a measured value.
 */
export function EstTag({ entry }: { entry?: Entry }) {
  const data = useData().data;
  if (!isTagged(entry)) return null;
  const text = data?.meta.estimate_kinds[entry!.e!]?.text ?? "Estimate";
  const city = entry!.f ? data?.byId[entry!.f]?.name ?? entry!.f : undefined;
  return <span className="est" title={city ? `${text}: ${city}` : text}>est</span>;
}

/**
 * The evidence-grade mark: three small bars, one filled for weak, two for fair, three for strong, in quiet grey (no
 * hue, so it never competes with the `est` tag). The title says the grade and why: the venue count, or the estimate kind.
 * It reads the catalog and the places through the cheap query hooks, not `useData`: the board mounts thousands of marks.
 *
 * @param props.entry - The value entry.
 * @returns The mark, or nothing for a gap or a computed measure (which carry no grade).
 */
export function GradeMark({ entry }: { entry?: Entry }) {
  const kinds = useMeta().data?.estimate_kinds;
  const places = usePlaces().data;
  if (entry?.v === undefined || !entry.q) return null;
  const text = gradeText(entry, kinds ?? {}, (id) => places?.find((p) => p.id === id)?.name ?? id) ?? entry.q;
  return (
    <span className={`grade ${entry.q}`} title={`Evidence ${text}`} role="img" aria-label={`Evidence ${text}`}>
      <i /><i /><i />
    </span>
  );
}

/**
 * The scope tag: `nat` for one figure that covers a whole country (the same number for every place there), `shared`
 * for the same figure and source in several places.
 *
 * @param props.entry - The value entry.
 * @returns The tag, or nothing for a figure of the place itself.
 */
export function ScopeTag({ entry }: { entry?: Entry }) {
  const byId = useData().data?.byId;
  const s = entry?.v !== undefined ? entry.s : undefined;
  if (!s) return null;
  if (s.k === "country") {
    return <span className="scope" title={`Country figure: one number for all of ${s.c}, the same for all ${s.n} places there with a value`}>nat</span>;
  }
  const names = (s.w ?? []).map((id) => byId?.[id]?.name ?? id).join(", ");
  return <span className="scope shared" title={`The same figure from the same source for ${s.n} places: this one and ${names}${s.n - 1 > (s.w?.length ?? 0) ? ", …" : ""}`}>shared</span>;
}

/**
 * A zone's colour dot.
 *
 * @param props.zone - Zone name.
 * @returns The dot.
 */
export function ZoneDot({ zone }: { zone: string }) {
  return <span className="zdot" style={{ background: ZONE_COLOR[zone] ?? "var(--color-ink-3)" }} aria-hidden="true" />;
}

/**
 * A measure's value for a place, as text; local money shows its own currency first.
 *
 * @param props.m - The measure.
 * @param props.entry - The entry.
 * @param props.local - Show the local amount when the value was converted.
 * @returns The text.
 */
export function ValueText({ m, entry, local = false }: { m: Measure; entry?: Entry; local?: boolean }) {
  if (entry?.v === undefined) return <span className="gap" title={entry?.g}>—</span>;
  if (local && entry.l && m.money !== "none") {
    return (
      <span>
        {money(entry.l[0], entry.l[1])} <span className="muted">≈ {fmt(m.kind, entry.v)}</span>
      </span>
    );
  }
  return <span>{fmt(m.kind, entry.v)}</span>;
}

/**
 * A clickable value that opens its evidence, with the est tag.
 *
 * @param props.m - The measure.
 * @param props.place - Place id.
 * @param props.entry - The entry.
 * @param props.local - Show the local amount.
 * @returns The value button.
 */
export function EvidenceValue({ m, place, entry, local = false }: { m: Measure; place: string; entry?: Entry; local?: boolean }) {
  const open = useUi((s) => s.openEvidence);
  return (
    <button type="button" className="v-link" style={{ border: 0, background: "none", font: "inherit", textAlign: "inherit" }} onClick={() => open({ place, measure: m.id })} title="Open the source">
      <ValueText m={m} entry={entry} local={local} />
      <GradeMark entry={entry} />
      <EstTag entry={entry} />
      <ScopeTag entry={entry} />
    </button>
  );
}

/**
 * True when the id is Tel Aviv.
 *
 * @param id - Place id.
 * @returns Whether it is home.
 */
export function isHome(id: string): boolean {
  return id === BASE;
}
