import type { ReactNode } from "react";
import "./badge.css";

/* Drawn, not written: a letter sits a little too high or too low in its line, and a shape sits in the middle. */
const SHAPES = {
  new: "M8.6 3.5H11.4L11 11.5H9ZM8.6 13.4H11.4V16.2H8.6Z",
  up: "M10 3 17 10.5H13V17H7V10.5H3Z",
  down: "M10 17 3 9.5H7V3H13V9.5H17Z",
  swap: "M6.5 3.5V6H16.5V8.5H6.5V11L2.5 7.25ZM13.5 9V11.5H3.5V14H13.5V16.5L17.5 12.75Z",
  star: "M10 2.5 12.2 7.6 17.7 8.1 13.5 11.7 14.8 17.1 10 14.2 5.2 17.1 6.5 11.7 2.3 8.1 7.8 7.6Z",
} as const;

/* Above this the number would not fit its room. */
const MOST = 99;

export interface BadgeProps {
  /** A symbol, or a number of things that wait. */
  sign: keyof typeof SHAPES | number;
  /** `call` asks to be looked at, `good` and `bad` judge, and the metals rank. */
  tone?: "call" | "good" | "bad" | "bronze" | "silver" | "gold";
  /** The corner of its parent that it sits on. Without one it stands in the line. */
  corner?: "top" | "bottom";
  /** What a screen reader says, where nothing else says it. */
  says?: string;
}

/** The one small circle on a corner that says something about what it sits on. */
export function Badge({ sign, tone = "call", corner, says }: BadgeProps): ReactNode {
  const place = corner === undefined ? "" : ` on-${corner}`;
  return (
    <span className={`badge badge-${tone}${place}`}>
      {typeof sign === "number" ? (
        <span aria-hidden="true">{sign > MOST ? `${MOST}+` : sign}</span>
      ) : (
        <svg viewBox="0 0 20 20" aria-hidden="true">
          <path fill="currentColor" d={SHAPES[sign]} />
        </svg>
      )}
      {says === undefined ? null : <span className="unseen">{says}</span>}
    </span>
  );
}
