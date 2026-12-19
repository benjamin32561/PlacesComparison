/**
 * The base data every page needs: catalog, places and the value matrix, with lookups.
 */

import { useMemo } from "react";

import { useMeta, usePlaces, useValues } from "../api/queries";
import type { Measure, Meta, Place, ValueMatrix } from "../api/types";
import { useUi } from "../store/ui";
import { BASE, passes, withoutWeak } from "./data";

/** Everything loaded and indexed. */
export interface Data {
  meta: Meta;
  places: Place[];
  values: ValueMatrix;
  /** The salary in use, USD: the visitor's, else `meta.gross_usd`. */
  salary: number;
  byId: Record<string, Place>;
  measure: Record<string, Measure>;
  headline: Measure[];
  base: Place;
  visible: Place[];
}

/**
 * Load and index the base data, and apply the persisted filters and the "Hide weak evidence" switch (when on, every
 * weak value in `values` is a gap, so no page needs to know about the switch).
 *
 * @returns `{ data }` when everything is loaded, else `{ loading }` or `{ error }`.
 */
export function useData(): { data?: Data; loading: boolean; error?: Error } {
  const meta = useMeta();
  const places = usePlaces();
  const values = useValues();
  const filters = useUi((s) => s.filters);
  const hideWeak = useUi((s) => s.hideWeak);
  const salary = useUi((s) => s.salary);
  const data = useMemo<Data | undefined>(() => {
    if (!meta.data || !places.data || !values.data) return undefined;
    const byId = Object.fromEntries(places.data.map((p) => [p.id, p]));
    const measure = Object.fromEntries(meta.data.measures.map((m) => [m.id, m]));
    return {
      meta: meta.data,
      places: places.data,
      values: hideWeak ? withoutWeak(values.data) : values.data,
      salary: salary ?? meta.data.gross_usd,
      byId,
      measure,
      headline: meta.data.measures.filter((m) => m.headline),
      base: byId[BASE],
      visible: places.data.filter((p) => passes(p, filters)),
    };
  }, [meta.data, places.data, values.data, filters, hideWeak, salary]);
  const error = (meta.error ?? places.error ?? values.error) as Error | null;
  return { data, loading: !data && !error, error: error ?? undefined };
}
