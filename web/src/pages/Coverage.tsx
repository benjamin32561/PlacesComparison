/**
 * Sources and coverage: what is measured, estimated or missing, by measure and topic, and who publishes the numbers.
 */

import * as d3 from "d3";
import { useState } from "react";
import { useNavigate } from "react-router";

import { useCoverage } from "../api/queries";
import { CoverageBars, coverParts } from "../charts/CoverageBars";
import { useTip, useWidth } from "../charts/hooks";
import { ErrorState, Loading, PageHead, Segmented, Tip } from "../components/ui";
import { nf } from "../lib/format";
import { useData } from "../lib/useData";

const DOMAIN_LABEL: Record<string, string> = {
  tax: "Tax", till: "Basket", rent: "Rent", crime: "Crime and safety", cars: "Cars",
  "place-facts": "Place facts", flights: "Flights", healthcare: "Healthcare", climate: "Climate", antisemitism: "Antisemitism",
};

/**
 * The coverage page.
 *
 * @returns The page.
 */
export default function Coverage() {
  const { data, error } = useData();
  const cov = useCoverage();
  const nav = useNavigate();
  const [scope, setScope] = useState<"headline" | "all" | "basket">("headline");
  if (error || cov.error) return <ErrorState error={(error ?? cov.error) as Error} />;
  if (!data || !cov.data) return <Loading />;
  const c = cov.data;
  const parts = coverParts(data.meta.estimate_kinds);
  const measures = scope === "headline" ? data.headline : scope === "basket" ? data.meta.measures.filter((m) => m.sku) : data.meta.measures.filter((m) => !m.sku);
  const tot = Object.values(c.domains).reduce(
    (a, d) => {
      for (const k of ["city", "suburb"] as const) {
        a.value += d[k].value ?? 0;
        a.gap += d[k].gap ?? 0;
        for (const [kk, n] of Object.entries(d[k])) if (kk.startsWith("est:") && kk !== "est:source") a.est += n;
      }
      return a;
    },
    { value: 0, gap: 0, est: 0 },
  );
  return (
    <div className="pagepad">
      <PageHead
        title="Sources and coverage"
        lede="Every cell on the site is either a sourced value or a gap that says why it is empty. Estimates are values too, labelled with their kind: the nearest city's figure for a suburb, a wider official area, a connection built from schedules, a one-bed rent ÷ 45 m²."
        actions={
          <div style={{ display: "flex", gap: 22 }}>
            <Fig k="Sourced values" v={nf(tot.value)} />
            <Fig k="Of which estimates" v={nf(tot.est)} />
            <Fig k="Gaps with a reason" v={nf(tot.gap)} />
            <Fig k="Publishers" v={nf(c.publishers.length)} />
          </div>
        }
      />
      <section className="panel panel-pad">
        <div className="toolbar" style={{ marginBottom: 8 }}>
          <h3 className="sub">By measure</h3>
          <span className="note" style={{ margin: 0 }}>Out of {data.places.length} places. Click a bar for the measure, its gaps and their reasons.</span>
          <span className="spacer" />
          <Segmented label="Measures" value={scope} onChange={setScope} options={[{ id: "headline", label: "Headline" }, { id: "all", label: "Every measure" }, { id: "basket", label: "Basket lines" }]} />
        </div>
        <div className="legend" style={{ marginBottom: 10 }}>
          {parts.map((p) => <span key={p.key}><i style={{ width: 10, height: 10, borderRadius: 2, background: p.color, display: "inline-block", border: "1px solid var(--color-rule)" }} />{p.label}</span>)}
        </div>
        <CoverageBars coverage={c} measures={measures} parts={parts} total={data.places.length} onPick={(id) => nav(`/measures/${id}`)} />
      </section>
      <div className="grid-2 section" style={{ alignItems: "start" }}>
        <section className="panel panel-pad">
          <h3 className="sub">By topic</h3>
          <p className="note">Every cell in every topic file, cities and suburbs.</p>
          <table className="tbl" style={{ marginTop: 8 }}>
            <thead><tr><th className="l">Topic</th><th>Cities: values</th><th>estimates</th><th>gaps</th><th>Suburbs: values</th><th>estimates</th><th>gaps</th></tr></thead>
            <tbody>
              {Object.entries(c.domains).map(([d, v]) => {
                const est = (k: "city" | "suburb") => Object.entries(v[k]).filter(([kk]) => kk.startsWith("est:") && kk !== "est:source").reduce((a, [, n]) => a + n, 0);
                return (
                  <tr key={d}>
                    <td className="l">{DOMAIN_LABEL[d] ?? d}</td>
                    <td>{nf(v.city.value ?? 0)}</td><td className="muted">{nf(est("city"))}</td><td className="muted">{nf(v.city.gap ?? 0)}</td>
                    <td>{nf(v.suburb.value ?? 0)}</td><td className="muted">{nf(est("suburb"))}</td><td className="muted">{nf(v.suburb.gap ?? 0)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </section>
        <section className="panel panel-pad">
          <h3 className="sub">Who publishes the numbers</h3>
          <p className="note">Cells backed by each source host (top 30).</p>
          <Publishers list={c.publishers.slice(0, 30)} />
        </section>
      </div>
    </div>
  );
}

/**
 * A labelled figure.
 *
 * @param props.k - Label.
 * @param props.v - Value.
 * @returns The figure.
 */
function Fig({ k, v }: { k: string; v: string }) {
  return (
    <div>
      <div className="muted" style={{ fontSize: 12 }}>{k}</div>
      <div style={{ font: "500 17px var(--font-sans)" }}>{v}</div>
    </div>
  );
}

/**
 * Horizontal bars of cells per publisher host.
 *
 * @param props.list - `[host, cells]` pairs.
 * @returns The chart.
 */
function Publishers({ list }: { list: [string, number][] }) {
  const { ref, width } = useWidth(400);
  const { tip, show, hide } = useTip();
  const left = 190, rowH = 17, H = list.length * rowH + 6;
  const x = d3.scaleLinear([0, d3.max(list, (d) => d[1]) ?? 1], [left, width - 40]);
  return (
    <div ref={ref} style={{ marginTop: 8 }}>
      <svg className="chart" width={width} height={H} role="img" aria-label="Cells per publisher">
        {list.map(([h, n], i) => (
          <g key={h} onMouseMove={(e) => show(e, <><b>{h}</b><div>{n} cells</div></>)} onMouseLeave={hide}>
            <text x={left - 8} y={i * rowH + 12} textAnchor="end" style={{ fontSize: 11.5, fill: "var(--color-ink)" }}>{h.length > 28 ? `${h.slice(0, 27)}…` : h}</text>
            <rect x={left} y={i * rowH + 3} width={Math.max(1, x(n) - left)} height={rowH - 5} rx={2} fill="oklch(0.66 0.08 252)" />
            <text x={x(n) + 5} y={i * rowH + 12} style={{ fontSize: 11, fill: "var(--color-ink-2)" }}>{n}</text>
          </g>
        ))}
      </svg>
      <Tip tip={tip} />
    </div>
  );
}
