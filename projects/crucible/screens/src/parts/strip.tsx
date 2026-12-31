import type { ReactNode } from "react";
import "./strip.css";

/** Things of one kind side by side, each as wide and as high as the others, with its words in the middle. */
export function Strip({ label, children }: { label: string; children: ReactNode }): ReactNode {
  return (
    <ul className="strip" aria-label={label}>
      {children}
    </ul>
  );
}
