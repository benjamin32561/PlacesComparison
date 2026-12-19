/**
 * The basket heatmap: places down, basket lines across, each cell coloured by its price against Tel Aviv's.
 */

import type { Entry, Place, Sku } from "../api/types";
import { Tip } from "../components/ui";
import { ABOVE, BASE, BELOW, mixOklch } from "../lib/data";
import { money, nf, short, taxText } from "../lib/format";
import { useTip, useWidth } from "./hooks";

const MID = "oklch(0.96 0.004 250)";

/**
 * A colour for a price ratio against Tel Aviv: teal cheaper, plum dearer, grey equal; capped at ×3 either way.
 *
 * @param ratio - Price ÷ Tel Aviv's price.
 * @returns Colour.
 */
export function ratioColor(ratio: number): string {
  const t = Math.max(-1, Math.min(1, Math.log(ratio) / Math.log(3)));
  return t < 0 ? mixOklch(MID, BELOW, -t) : mixOklch(MID, ABOVE, t);
}

/**
 * The heatmap.
 *
 * @param props.skus - Basket lines (columns).
 * @param props.rows - Basket entries by place.
 * @param props.ids - Places (rows), in order.
 * @param props.byId - Places.
 * @param props.till - Compare prices at the till (tax included) rather than on the shelf.
 * @param props.onCell - Open one cell's evidence.
 * @returns The SVG.
 */
export function Heatmap({ skus, rows, ids, byId, till = true, onCell }: { skus: Sku[]; rows: Record<string, Record<string, Entry>>; ids: string[]; byId: Record<string, Place>; till?: boolean; onCell: (place: string, sku: string) => void }) {
  const price = (e: Entry | undefined) => (till ? e?.p : e?.v);
  const { ref, width } = useWidth();
  const { tip, show, hide } = useTip();
  const left = 150, top = 118, cell = Math.max(10, Math.min(20, Math.floor((width - left - 10) / skus.length)));
  const H = top + ids.length * 15 + 6;
  const base = rows[BASE] ?? {};
  return (
    <div ref={ref} style={{ overflowX: "auto" }}>
      <svg className="chart" width={Math.max(width, left + skus.length * cell + 10)} height={H} role="img" aria-label="Basket prices against Tel Aviv">
        {skus.map((s, j) => (
          <text key={s.id} transform={`translate(${left + j * cell + cell / 2 + 3},${top - 6}) rotate(-60)`} style={{ fontSize: 10.5, fill: "var(--color-ink-2)" }}>
            {s.name.split(",")[0].split(" (")[0].slice(0, 22)}
          </text>
        ))}
        {ids.map((id, i) => (
          <g key={id}>
            <text x={left - 8} y={top + i * 15 + 11} textAnchor="end" style={{ fontSize: 11.5, fill: id === BASE ? "var(--color-home-strong)" : "var(--color-ink)", fontWeight: id === BASE ? 600 : 400 }}>
              {short(byId[id]?.name ?? "")}
            </text>
            {skus.map((s, j) => {
              const e = rows[id]?.[s.id];
              const b = price(base[s.id]);
              const pv = price(e);
              const has = pv !== undefined;
              const ratio = has && b ? pv / b : undefined;
              return (
                <rect
                  key={s.id}
                  x={left + j * cell}
                  y={top + i * 15}
                  width={cell - 1}
                  height={14}
                  rx={2}
                  fill={!has ? "#fff" : id === BASE ? "oklch(0.86 0.06 252)" : ratio ? ratioColor(ratio) : MID}
                  stroke={!has ? "var(--color-rule)" : "none"}
                  strokeDasharray={!has ? "2 2" : undefined}
                  style={{ cursor: "pointer" }}
                  onMouseMove={(ev) =>
                    show(ev, (
                      <>
                        <b>{byId[id]?.name}</b> · {s.name.split(",")[0]}
                        {has ? (
                          <>
                            <div className="r"><span>Shelf</span><span>{e!.l ? `${money(e!.l[0], e!.l[1])} ≈ ` : ""}{money(e!.v!, "USD")}</span></div>
                            {e!.t && <div className="r"><span>Tax</span><span>{taxText(e!.t)}</span></div>}
                            {e!.p !== undefined && <div className="r"><span>At the till</span><span>{money(e!.p, "USD")}</span></div>}
                            {b !== undefined && id !== BASE && <div className="r"><span>Tel Aviv</span><span>{money(b, "USD")} · ×{nf(ratio ?? 1, 2)}</span></div>}
                          </>
                        ) : (
                          <div style={{ opacity: 0.85 }}>{e?.g ?? "no value"}</div>
                        )}
                      </>
                    ))
                  }
                  onMouseLeave={hide}
                  onClick={() => onCell(id, s.id)}
                />
              );
            })}
          </g>
        ))}
      </svg>
      <Tip tip={tip} />
    </div>
  );
}
