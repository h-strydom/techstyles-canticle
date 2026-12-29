import type { ReactNode } from "react";
import { Steady } from "./steady.tsx";
import { Tip } from "./tip.tsx";
import "./button.css";

/** A button either does something, or says why it cannot. */
export type ButtonProps = {
  label: string;
  /** `main` is the thing to do, `quiet` is all the rest, `big` is the one thing of a screen. */
  look?: "main" | "quiet" | "big";
  /** Every label that this button can show, so that it keeps one width. */
  sizedFor?: readonly string[];
} & (
  | { onPress: () => void; hint?: string; unavailable?: never }
  | { unavailable: string; onPress?: never; hint?: never }
);

export function Button({ label, look = "main", sizedFor = [], onPress, hint, unavailable }: ButtonProps): ReactNode {
  const note = unavailable ?? hint;
  const content = <Steady now={label} all={sizedFor} />;
  const press = {
    type: "button",
    className: `button ${look}`,
    "aria-disabled": unavailable !== undefined,
    onClick: onPress,
  } as const;
  if (note === undefined) {
    return <button {...press}>{content}</button>;
  }
  return (
    <Tip title={note}>
      {(host) => (
        <button {...press} {...host}>
          {content}
        </button>
      )}
    </Tip>
  );
}
