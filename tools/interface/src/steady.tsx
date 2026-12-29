import type { ReactNode } from "react";
import "./steady.css";

/** A word that keeps the width of the widest of the words that can stand in its place. */
export function Steady({ now, all }: { now: string; all: readonly string[] }): ReactNode {
  return (
    <span className="steady">
      <span>{now}</span>
      {all.map((other) => (
        <span key={other} className="steady-room" aria-hidden="true">
          {other}
        </span>
      ))}
    </span>
  );
}
