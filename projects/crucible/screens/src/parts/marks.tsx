import type { ReactNode } from "react";
import "./marks.css";

/** Diamonds, some of them filled: wins toward the next run, or swaps used. How many there are is the core's word. */
export function Marks({ count, of, what }: { count: number; of: number; what: "wins" | "swaps used" }): ReactNode {
  return (
    <span className="marks">
      <span className="unseen">{`${count} of ${of} ${what}`}</span>
      {Array.from({ length: of }, (_, place) => (
        <i key={place} className={place < count ? "on" : ""} aria-hidden="true" />
      ))}
    </span>
  );
}
