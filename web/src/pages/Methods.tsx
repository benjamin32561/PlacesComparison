/**
 * Methods: the project's documents (README, product and design notes, methods, protocols), rendered.
 */

import Markdown from "react-markdown";
import { Link, useNavigate, useParams } from "react-router";
import remarkGfm from "remark-gfm";

import { useDoc } from "../api/queries";
import { ErrorState, Loading } from "../components/ui";
import { useData } from "../lib/useData";

/**
 * The methods page.
 *
 * @returns The page.
 */
export default function Methods() {
  const { slug } = useParams();
  const { data, error } = useData();
  const current = slug ?? "readme";
  const nav = useNavigate();
  const doc = useDoc(current);
  if (error) return <ErrorState error={error} />;
  if (!data) return <Loading />;
  const groups: [string, typeof data.meta.docs][] = [
    ["Project", data.meta.docs.filter((d) => ["readme", "product", "design"].includes(d.slug))],
    ["How each topic is collected", data.meta.docs.filter((d) => d.slug.startsWith("methods-"))],
    ["Rules and decisions", data.meta.docs.filter((d) => !d.slug.startsWith("methods-") && !["readme", "product", "design"].includes(d.slug))],
  ];
  return (
    <div className="with-rail" style={{ gridTemplateColumns: "280px minmax(0, 1fr)" }}>
      <aside className="rail" aria-label="Documents">
        {groups.map(([g, docs]) => (
          <div key={g}>
            <div style={{ font: "600 11.5px var(--font-sans)", color: "var(--color-ink-3)", padding: "14px 8px 4px" }}>{g}</div>
            {docs.map((d) => (
              <Link key={d.slug} to={`/methods/${d.slug}`} style={{ display: "block", padding: "5px 8px", borderRadius: 6, fontSize: 13, background: d.slug === current ? "var(--color-home-tint)" : undefined, color: d.slug === current ? "var(--color-home-strong)" : "var(--color-ink-2)", fontWeight: d.slug === current ? 600 : 400 }}>
                {d.title}
              </Link>
            ))}
          </div>
        ))}
      </aside>
      <div className="pagepad">
        <select className="input rail-pick" value={current} onChange={(e) => nav(`/methods/${e.target.value}`)} aria-label="Document">
          {groups.map(([g, docs]) => (
            <optgroup key={g} label={g}>{docs.map((d) => <option key={d.slug} value={d.slug}>{d.title}</option>)}</optgroup>
          ))}
        </select>
        {doc.isLoading && <div className="skel" style={{ height: 400, maxWidth: 760 }} />}
        {doc.error && <ErrorState error={doc.error as Error} />}
        {doc.data && (
          <article className="prose">
            <div className="crumbs mono">{doc.data.file}</div>
            <Markdown remarkPlugins={[remarkGfm]}>{doc.data.markdown}</Markdown>
          </article>
        )}
      </div>
    </div>
  );
}
