import type { ReactNode } from "react";
import "./pager.css";

/** Turns the pages of a list. It keeps its place when there is one page only, so nothing moves. */
export function Pager({
  page,
  pages,
  onPage,
}: {
  page: number;
  pages: number;
  onPage: (page: number) => void;
}): ReactNode {
  const all = Array.from({ length: pages }, (_, at) => at);
  return (
    <nav className="pager" aria-label="Pages">
      <button type="button" aria-label="Page before" disabled={page === 0} onClick={() => onPage(page - 1)}>
        ◀
      </button>
      <span className="pager-pages">
        {all.map((at) => (
          <button
            type="button"
            key={at}
            aria-label={`Page ${at + 1}`}
            aria-current={at === page ? "page" : undefined}
            onClick={() => onPage(at)}
          >
            <span>{at + 1}</span>
          </button>
        ))}
      </span>
      <button type="button" aria-label="Next page" disabled={page === pages - 1} onClick={() => onPage(page + 1)}>
        ▶
      </button>
    </nav>
  );
}
