/**
 * The evidence sheet: one cell with its value, its position among all cities, and its full provenance.
 */

import { useQuery } from "@tanstack/react-query";
import { X } from "lucide-react";
import type { ReactNode } from "react";
import { Link } from "react-router";

import { getJson } from "../api/client";
import type { Cell } from "../api/types";
import { gradeText, statsOf } from "../lib/data";
import { money, readableDate } from "../lib/format";
import { useData } from "../lib/useData";
import { useUi, type EvidenceRef } from "../store/ui";
import { DiffChip, Strip, ValueText } from "./marks";

const SHOWN = new Set(["value", "gap", "source", "url", "note", "as_of", "currency", "local_value", "estimate", "estimate_kind", "copied_from", "price_kind"]);
const SOURCE_ESTIMATE = "The publisher marks this figure as an estimate";

/**
 * Turn URLs in text into links.
 *
 * @param text - Any text.
 * @returns Text and anchor nodes.
 */
function linkify(text: string): ReactNode[] {
  return text.split(/(https?:\/\/[^\s)<>"]+)/g).map((part, i) =>
    /^https?:\/\//.test(part) ? (
      <a key={i} href={part} target="_blank" rel="noreferrer">
        {part}
      </a>
    ) : (
      part
    ),
  );
}

/**
 * The sheet for one evidence reference.
 *
 * @param props.evidence - Place and measure, or place, domain and path.
 * @returns The sheet column.
 */
export function EvidenceSheet({ evidence }: { evidence: EvidenceRef }) {
  const { data } = useData();
  const close = useUi((s) => s.openEvidence);
  const m = evidence.measure ? data?.measure[evidence.measure] : undefined;
  // A computed measure (a basket total, the basket tax, a rule's rate) reads no single cell: its "how" sentence is the evidence.
  // So does one computed from the income law at the chosen salary (income tax A, forced savings B, income-based health):
  // the stored cell holds the default salary's figure, so the law's own sentence says how this one was made.
  const law = !!m?.derive?.startsWith("law:");
  const computed = !!m?.derive && (m.path.length === 0 || law);
  const domain = m?.domain ?? evidence.domain;
  const path = computed ? undefined : m?.path ?? evidence.path;
  const q = useQuery({
    queryKey: ["cell", domain, evidence.place, path?.join(".")],
    queryFn: ({ signal }) => getJson<{ cell: Cell | null }>(`/api/cell?domain=${domain}&place=${evidence.place}&path=${path?.join(".")}`, signal),
    enabled: !!domain && !!path,
  });
  if (!data) return null;
  const place = data.byId[evidence.place];
  const cell = q.data?.cell;
  const entry = m ? data.values[evidence.place]?.[m.id] : undefined;
  const grade = gradeText(entry, data.meta.estimate_kinds, (id) => data.byId[id]?.name ?? id);
  const gradeRow = grade && (
    <>
      <dt>Evidence</dt>
      <dd>{grade[0].toUpperCase() + grade.slice(1)}</dd>
    </>
  );
  const st = m ? statsOf(data.values, m, data.places.filter((p) => p.kind === "city").map((p) => p.id)) : null;
  const source = (cell?.source as string | undefined) ?? (cell?.url as string | undefined);
  const kind = (cell?.estimate_kind as string | undefined) ?? (cell?.estimate ? "source" : undefined);
  const rest = cell ? Object.entries(cell).filter(([k, v]) => !SHOWN.has(k) && v !== null && v !== "" && typeof v !== "object") : [];
  const title = m ? m.label : evidence.label ?? path?.join(" › ");

  return (
    <aside className="sheet" aria-label="Evidence">
      <button type="button" className="btn quiet sm close" onClick={() => close(null)} aria-label="Close the evidence">
        <X size={15} />
      </button>
      <div className="crumb">
        <Link to={`/place/${place.id}`}>{place.name}</Link> · {m?.theme ?? domain}
      </div>
      <h2>{title}</h2>
      {m && <div className="note">{m.unit}</div>}
      {q.isLoading && <div className="skel" style={{ height: 30, width: 160, marginTop: 14 }} />}
      {computed && m && (
        <>
          <div className="big"><ValueText m={m} entry={entry} local={law} /></div>
          {entry?.v !== undefined && evidence.place !== data.base.id && <DiffChip m={m} v={entry.v} base={data.values[data.base.id]?.[m.id]?.v} long />}
          <dl>
            <dt>{entry?.v === undefined ? "Why empty" : "How"}</dt>
            <dd>{entry?.d ?? entry?.g}</dd>
            <dt>What</dt>
            <dd>{m.description}</dd>
            {gradeRow}
            {law ? (
              <>
                <dt>Salary</dt>
                <dd>{money(data.salary, "USD", 0)} gross a year, the salary set in the sidebar.</dd>
              </>
            ) : (
              <>
                <dt>Prices</dt>
                <dd>Each basket line's own source, tax rule and rate are on the basket page.</dd>
              </>
            )}
          </dl>
        </>
      )}
      {cell === null && !computed && <p className="gap">This field does not exist for this place.</p>}
      {cell && (
        <>
          <div className="big">{m ? <ValueText m={m} entry={entry} local /> : cell.value === null ? <span className="gap">No value</span> : String(cell.value)}</div>
          {m && entry?.v !== undefined && evidence.place !== data.base.id && <DiffChip m={m} v={entry.v} base={data.values[data.base.id]?.[m.id]?.v} long />}
          {m && st && (
            <div style={{ marginTop: 16 }}>
              <Strip st={st} value={entry?.v} width={336} height={26} />
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, color: "var(--color-ink-3)" }}>
                <span>lowest city</span>
                {st.base !== undefined && <span style={{ color: "var(--color-home-strong)" }}>Tel Aviv</span>}
                <span>highest city</span>
              </div>
            </div>
          )}
          <dl>
            {entry?.d && (
              <>
                <dt>How</dt>
                <dd>{linkify(entry.d)}</dd>
              </>
            )}
            {entry?.v !== undefined && entry.s && (
              <>
                <dt>Covers</dt>
                <dd>
                  {entry.s.k === "country"
                    ? `All of ${entry.s.c}: one national figure, the same for all ${entry.s.n} places there with a value.`
                    : `The same figure from the same source for ${entry.s.n} places: this one and ${(entry.s.w ?? []).map((id) => data.byId[id]?.name ?? id).join(", ")}.`}
                </dd>
              </>
            )}
            {m?.derive && !computed && (
              <>
                <dt>From</dt>
                <dd>The cell below; its source, date and note follow.</dd>
              </>
            )}
            {cell.value === null && (
              <>
                <dt>Why empty</dt>
                <dd>{linkify(String(cell.gap ?? "No reason recorded."))}</dd>
              </>
            )}
            {source && (
              <>
                <dt>Source</dt>
                <dd>{linkify(source)}</dd>
              </>
            )}
            {m?.description && (
              <>
                <dt>What</dt>
                <dd>{m.description}</dd>
              </>
            )}
            {typeof cell.as_of === "string" && (
              <>
                <dt>Read</dt>
                <dd>{readableDate(String(cell.as_of))}</dd>
              </>
            )}
            {typeof cell.local_value === "number" && cell.currency && (
              <>
                <dt>Local</dt>
                <dd>
                  {money(cell.local_value, String(cell.currency))} at the locked rate of {data.meta.fx.as_of}
                </dd>
              </>
            )}
            <dt>Status</dt>
            <dd>{cell.value === null ? "Gap" : kind === "source" ? SOURCE_ESTIMATE : kind ? data.meta.estimate_kinds[kind]?.text ?? `Estimate (${kind})` : "Measured"}</dd>
            {gradeRow}
            {typeof cell.copied_from === "string" && (
              <>
                <dt>From</dt>
                <dd>
                  <Link to={`/place/${String(cell.copied_from)}`}>{data.byId[String(cell.copied_from)]?.name ?? String(cell.copied_from)}</Link>
                </dd>
              </>
            )}
            {typeof cell.note === "string" && cell.note && (
              <>
                <dt>Note</dt>
                <dd>{linkify(String(cell.note))}</dd>
              </>
            )}
            {rest.map(([k, v]) => (
              <FragmentRow key={k} k={k} v={String(v)} />
            ))}
          </dl>
        </>
      )}
      <div style={{ marginTop: 22, display: "flex", gap: 8, flexWrap: "wrap" }}>
        <Link className="btn" to={`/place/${place.id}`}>
          Open {place.name}
        </Link>
        {computed && !law && (
          <Link className="btn" to={`/basket?place=${place.id}`}>
            The basket of {place.name}
          </Link>
        )}
        {m && (
          <Link className="btn" to={`/measures/${m.id}`}>
            {m.label} everywhere
          </Link>
        )}
      </div>
    </aside>
  );
}

/**
 * One extra provenance field.
 *
 * @param props.k - Field name.
 * @param props.v - Field value.
 * @returns A dt/dd pair.
 */
function FragmentRow({ k, v }: { k: string; v: string }) {
  return (
    <>
      <dt>{k.replace(/_/g, " ")}</dt>
      <dd>{linkify(v)}</dd>
    </>
  );
}
