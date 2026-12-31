import type { ReactNode } from "react";
import "./pager.css";

/* As many places as a list of many pages shows: the first, the last, five around the open one, and two gaps. */
const PLACES = 9;
const AROUND = 2;

/* The pages that get a button, in order, and null where some are left out. Always PLACES of them, so nothing moves. */
function places(page: number, pages: number): (number | null)[] {
  const run = (from: number, length: number): number[] => Array.from({ length }, (_, at) => from + at);
  if (pages <= PLACES) {
    return run(0, pages);
  }
  const edge = PLACES - 2;
  if (page < edge - AROUND) {
    return [...run(0, edge), null, pages - 1];
  }
  if (page >= pages - edge + AROUND) {
    return [0, null, ...run(pages - edge, edge)];
  }
  return [0, null, ...run(page - AROUND, AROUND * 2 + 1), null, pages - 1];
}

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
  return (
    <nav className="pager" aria-label="Pages">
      <button type="button" aria-label="Page before" disabled={page === 0} onClick={() => onPage(page - 1)}>
        ◀
      </button>
      <span className="pager-pages">
        {places(page, pages).map((at, place) =>
          at === null ? (
            <span key={`gap ${place < PLACES / 2 ? "before" : "after"}`} className="pager-gap">
              …
            </span>
          ) : (
            <button
              type="button"
              key={at}
              aria-label={`Page ${at + 1}`}
              aria-current={at === page ? "page" : undefined}
              onClick={() => onPage(at)}
            >
              <span>{at + 1}</span>
            </button>
          ),
        )}
      </span>
      <button type="button" aria-label="Next page" disabled={page === pages - 1} onClick={() => onPage(page + 1)}>
        ▶
      </button>
    </nav>
  );
}
