/**
 * Interface state that persists across sessions: filters, board columns and mode, pins, the lens, the open evidence.
 */

import { create } from "zustand";
import { persist } from "zustand/middleware";

import type { Filters } from "../lib/data";

/** The cell the evidence sheet shows. */
export interface EvidenceRef {
  place: string;
  measure?: string;
  domain?: string;
  path?: string[];
  label?: string;
}

/** One lens weight: how much a measure counts, and which direction the owner prefers. */
export interface LensWeight {
  weight: number;
  prefer: "lower" | "higher";
}

export type BoardMode = "values" | "diff" | "strips";

/** How differences against Tel Aviv are said: in the measure's own units, or as a percentage of Tel Aviv's value. */
export type DiffAs = "amount" | "percent";

/** Basket prices as paid at the till (sales tax added where the shelf excludes it) or as on the shelf. */
export type PriceAs = "till" | "shelf";

interface UiState {
  filters: Filters;
  columns: string[] | null;
  mode: BoardMode;
  sort: { id: string; desc: boolean } | null;
  pins: string[];
  lens: Record<string, LensWeight>;
  evidence: EvidenceRef | null;
  paletteOpen: boolean;
  diffAs: DiffAs;
  priceAs: PriceAs;
  /** Treat every value with weak evidence as a gap, on every page (applied once, in `useData` and `useBasket`). */
  hideWeak: boolean;
  setHideWeak: (on: boolean) => void;
  /** The visitor's gross salary, whole USD; null is the default (`meta.gross_usd`, which the API assumes without `?salary=`). */
  salary: number | null;
  setSalary: (salary: number | null) => void;
  setDiffAs: (d: DiffAs) => void;
  setPriceAs: (p: PriceAs) => void;
  setFilters: (f: Partial<Filters>) => void;
  setColumns: (ids: string[] | null) => void;
  setMode: (m: BoardMode) => void;
  setSort: (s: { id: string; desc: boolean } | null) => void;
  togglePin: (id: string) => void;
  setPins: (ids: string[]) => void;
  setLens: (id: string, w: LensWeight | null) => void;
  resetLens: () => void;
  openEvidence: (e: EvidenceRef | null) => void;
  setPalette: (open: boolean) => void;
}

export const MAX_PINS = 6;

const DEFAULT_LENS: Record<string, LensWeight> = {
  A_pct: { weight: 3, prefer: "lower" },
  rent_m2: { weight: 3, prefer: "lower" },
  homicide: { weight: 2, prefer: "lower" },
  flight: { weight: 2, prefer: "lower" },
  daylight: { weight: 1, prefer: "higher" },
  coldest: { weight: 1, prefer: "higher" },
};

/**
 * The persisted UI store.
 *
 * @returns The zustand hook.
 */
export const useUi = create<UiState>()(
  persist(
    (set) => ({
      filters: { zones: [], kind: "city", query: "" },
      columns: null,
      mode: "values",
      sort: null,
      pins: [],
      lens: DEFAULT_LENS,
      evidence: null,
      paletteOpen: false,
      diffAs: "amount",
      priceAs: "till",
      hideWeak: false,
      setHideWeak: (hideWeak) => set({ hideWeak }),
      salary: null,
      setSalary: (salary) => set({ salary }),
      setDiffAs: (diffAs) => set({ diffAs }),
      setPriceAs: (priceAs) => set({ priceAs }),
      setFilters: (f) => set((s) => ({ filters: { ...s.filters, ...f } })),
      setColumns: (columns) => set({ columns }),
      setMode: (mode) => set({ mode }),
      setSort: (sort) => set({ sort }),
      togglePin: (id) =>
        set((s) => ({ pins: s.pins.includes(id) ? s.pins.filter((p) => p !== id) : [...s.pins, id].slice(-MAX_PINS) })),
      setPins: (pins) => set({ pins: pins.slice(-MAX_PINS) }),
      setLens: (id, w) =>
        set((s) => {
          const lens = { ...s.lens };
          if (w) lens[id] = w;
          else delete lens[id];
          return { lens };
        }),
      resetLens: () => set({ lens: DEFAULT_LENS }),
      openEvidence: (evidence) => set({ evidence }),
      setPalette: (paletteOpen) => set({ paletteOpen }),
    }),
    {
      name: "places.ui",
      partialize: (s) => ({ filters: s.filters, columns: s.columns, mode: s.mode, sort: s.sort, pins: s.pins, lens: s.lens, diffAs: s.diffAs, priceAs: s.priceAs, hideWeak: s.hideWeak, salary: s.salary }),
    },
  ),
);
