import type { ReactNode } from "react";
import { Hint, type TipText } from "./tip.tsx";
import "./shield.css";

/** The shield of a civilisation. Its name shows on hover and on focus. */
export function Shield({
  civilisation,
  art,
  size = "medium",
  tip = { title: civilisation },
}: {
  civilisation: string;
  art: string;
  size?: "small" | "medium" | "large";
  tip?: TipText;
}): ReactNode {
  return (
    <Hint tip={tip} label={civilisation} className={`shield ${size}`}>
      <img src={art} alt="" />
    </Hint>
  );
}
