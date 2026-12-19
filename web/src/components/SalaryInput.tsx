/**
 * The sidebar's salary setting: a gross salary in whole dollars that every money figure is computed at.
 */

import { useEffect, useState } from "react";

import { useMeta } from "../api/queries";
import { clampSalary, SALARY_MAX, SALARY_MIN } from "../lib/data";
import { money } from "../lib/format";
import { useUi } from "../store/ui";

/**
 * The salary section of the sidebar: a dollar input and, when the salary is not the default, a link back to it.
 * Typing only changes a draft; the salary is committed (and the data refetched) on blur or Enter, rounded to whole
 * dollars and clamped to the API's range. A salary equal to the default (`meta.gross_usd`) is stored as the default.
 * The default comes from `useMeta`, not `useData`, so the input stays mounted while the values reload.
 *
 * @returns The heading, input and reset link, or nothing while the catalog loads.
 */
export function SalarySection() {
  const fallback = useMeta().data?.gross_usd;
  const salary = useUi((s) => s.salary);
  const setSalary = useUi((s) => s.setSalary);
  const current = salary ?? fallback ?? 0;
  const [draft, setDraft] = useState(String(current));
  useEffect(() => setDraft(String(current)), [current]);
  if (fallback === undefined) return null;

  /** Commit the draft: a valid number becomes the salary, anything else returns to the salary in use. */
  const commit = () => {
    const n = clampSalary(Number(draft));
    if (n === null || draft.trim() === "") setDraft(String(current));
    else {
      setDraft(String(n));
      setSalary(n === fallback ? null : n);
    }
  };

  return (
    <>
      <h4>Salary</h4>
      <div className="label" style={{ padding: "0 8px" }}>
        <label className="salary">
          <span className="pre" aria-hidden="true">$</span>
          <input
            className="input"
            type="number"
            inputMode="numeric"
            min={SALARY_MIN}
            max={SALARY_MAX}
            step={5000}
            value={draft}
            aria-label="Gross salary, dollars a year"
            title={`Gross salary in dollars a year, ${money(SALARY_MIN, "USD", 0)} to ${money(SALARY_MAX, "USD", 0)}. Income tax, forced savings, health and the money page are computed at it. Press Enter or leave the box to apply.`}
            onChange={(e) => setDraft(e.target.value)}
            onBlur={commit}
            onKeyDown={(e) => e.key === "Enter" && e.currentTarget.blur()}
          />
        </label>
        {salary !== null && (
          <button type="button" className="linkish" style={{ margin: "4px 0 0" }} onClick={() => setSalary(null)}>
            Reset to {money(fallback, "USD", 0)}
          </button>
        )}
      </div>
    </>
  );
}
