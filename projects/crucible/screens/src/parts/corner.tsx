import type { ReactNode } from "react";
import { Hint } from "interface";
import "./corner.css";

/**
 * A sign in one corner of a map. The corner has a fixed meaning, its `title`. Without a picture, the roll has
 * nothing for this corner: the frame stays, dashed and empty, and the word says what holds instead.
 */
export function CornerSign({
  title,
  name,
  more = "",
  lines,
  art,
  at,
}: {
  title: string;
  name: string;
  /** Counts what has no room under the sign, such as "and 2 more". */
  more?: string;
  lines: readonly string[];
  art?: string | undefined;
  at: "top-left" | "top-right" | "bottom-left" | "bottom-right";
}): ReactNode {
  return (
    <Hint
      tip={{ title: `${title}: ${name}`, lines }}
      label={`${title}: ${lines.join(", ")}`}
      className={`corner-sign ${at} ${art === undefined ? "quiet" : ""}`}
    >
      {art === undefined ? <span className="corner-picture" /> : <img className="corner-picture" src={art} alt="" />}
      <span className="corner-words">
        <span>{name}</span>
        {more === "" ? null : <span>{more}</span>}
      </span>
    </Hint>
  );
}
