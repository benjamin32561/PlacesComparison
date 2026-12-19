/**
 * Query hooks over the read API. Every hook shares one cache; the server's ETags keep refetches cheap.
 */

import { useQuery } from "@tanstack/react-query";

import { moneyWithoutWeak, withoutWeak } from "../lib/data";
import { useUi } from "../store/ui";
import { getJson } from "./client";
import type { BasketPayload, Coverage, DocBody, Health, Meta, MoneyRow, Place, PlaceDetail, ValueMatrix } from "./types";

const STALE = 60_000;

/**
 * Server liveness and data freshness; polled every 30 s for the sidebar's status line.
 *
 * @returns The query.
 */
export function useHealth() {
  return useQuery({ queryKey: ["health"], queryFn: ({ signal }) => getJson<Health>("/api/health", signal), refetchInterval: 30_000, retry: 0 });
}

/**
 * The catalog, themes, zones, FX, basket lines and docs list.
 *
 * @returns The query.
 */
export function useMeta() {
  return useQuery({ queryKey: ["meta"], queryFn: ({ signal }) => getJson<Meta>("/api/meta", signal), staleTime: STALE });
}

/**
 * Every place.
 *
 * @returns The query.
 */
export function usePlaces() {
  return useQuery({ queryKey: ["places"], queryFn: ({ signal }) => getJson<Place[]>("/api/places", signal), staleTime: STALE });
}

/**
 * The visitor's salary as an address suffix: `?salary=100000`, or nothing for the default (the API then uses `meta.gross_usd`).
 *
 * @param salary - The chosen salary, or null for the default.
 * @returns The query string, with its `?`, or an empty string.
 */
function salaryQuery(salary: number | null): string {
  return salary === null ? "" : `?salary=${salary}`;
}

/**
 * Every measure for every place, at the chosen salary (income tax A, forced savings B, health and the shares of gross depend on it).
 *
 * @returns The query.
 */
export function useValues() {
  const salary = useUi((s) => s.salary);
  return useQuery({ queryKey: ["values", salary], queryFn: ({ signal }) => getJson<ValueMatrix>(`/api/values${salaryQuery(salary)}`, signal), staleTime: STALE });
}

/**
 * Money at the chosen salary for every place. With the "Hide weak evidence" switch on, weak parts are gaps (as in `useData`).
 *
 * @returns The query.
 */
export function useMoney() {
  const salary = useUi((s) => s.salary);
  const hideWeak = useUi((s) => s.hideWeak);
  return useQuery({
    queryKey: ["money", salary],
    queryFn: ({ signal }) => getJson<Record<string, MoneyRow>>(`/api/money${salaryQuery(salary)}`, signal),
    select: (rows) => (hideWeak ? moneyWithoutWeak(rows) : rows),
    staleTime: STALE,
  });
}

/**
 * The 44 basket lines for every place. With the "Hide weak evidence" switch on, weak lines are gaps (as in `useData`).
 *
 * @returns The query.
 */
export function useBasket() {
  const hideWeak = useUi((s) => s.hideWeak);
  return useQuery({
    queryKey: ["basket"],
    queryFn: ({ signal }) => getJson<BasketPayload>("/api/basket", signal),
    select: (b) => (hideWeak ? { ...b, rows: withoutWeak(b.rows) } : b),
    staleTime: STALE,
  });
}

/**
 * Coverage by topic and measure.
 *
 * @returns The query.
 */
export function useCoverage() {
  return useQuery({ queryKey: ["coverage"], queryFn: ({ signal }) => getJson<Coverage>("/api/coverage", signal), staleTime: STALE });
}

/**
 * Everything on one place, at the chosen salary.
 *
 * @param id - Place id.
 * @returns The query (disabled without an id).
 */
export function usePlaceDetail(id: string | undefined) {
  const salary = useUi((s) => s.salary);
  return useQuery({
    queryKey: ["place", id, salary],
    queryFn: ({ signal }) => getJson<PlaceDetail>(`/api/places/${encodeURIComponent(id ?? "")}${salaryQuery(salary)}`, signal),
    enabled: !!id,
    staleTime: STALE,
  });
}

/**
 * One allow-listed document.
 *
 * @param slug - Document slug.
 * @returns The query (disabled without a slug).
 */
export function useDoc(slug: string | undefined) {
  return useQuery({ queryKey: ["doc", slug], queryFn: ({ signal }) => getJson<DocBody>(`/api/docs/${encodeURIComponent(slug ?? "")}`, signal), enabled: !!slug, staleTime: STALE });
}
