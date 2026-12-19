/**
 * Chart plumbing: responsive width and pointer tooltips.
 */

import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";

import type { TipState } from "../components/ui";

/**
 * Track an element's content width.
 *
 * @param fallback - Width before the first measurement.
 * @param min - Smallest width reported.
 * @returns A ref to attach and the current width in px.
 */
export function useWidth<T extends HTMLElement = HTMLDivElement>(fallback = 800, min = 280) {
  const ref = useRef<T>(null);
  const [w, setW] = useState(fallback);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const ro = new ResizeObserver(([e]) => setW(Math.max(min, Math.floor(e.contentRect.width))));
    ro.observe(el);
    return () => ro.disconnect();
  }, [min]);
  return { ref, width: w };
}

/**
 * A tooltip driven by pointer events.
 *
 * @returns The tooltip state, a function to show content at an event's position, and one to hide it.
 */
export function useTip() {
  const [tip, setTip] = useState<TipState | null>(null);
  const show = useCallback((e: { clientX: number; clientY: number }, content: ReactNode) => setTip({ x: e.clientX, y: e.clientY, content }), []);
  const hide = useCallback(() => setTip(null), []);
  return { tip, show, hide };
}
