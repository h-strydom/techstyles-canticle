import type { ReactNode } from "react";
import "./base.css";
import "./marks.css";

const PLACES = [0, 1, 2] as const;

/** Three diamonds: wins toward the next run, or swaps used. */
export function Marks({ count, what }: { count: 0 | 1 | 2 | 3; what: "wins" | "swaps used" }): ReactNode {
  return (
    <span className="marks">
      <span className="unseen">{`${count} of ${PLACES.length} ${what}`}</span>
      {PLACES.map((place) => (
        <i key={place} className={place < count ? "on" : ""} aria-hidden="true" />
      ))}
    </span>
  );
}
