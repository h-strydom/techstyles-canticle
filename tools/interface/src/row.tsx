import type { ReactNode } from "react";
import "./row.css";

/** Rows under each other, whose columns line up. */
export function Rows({ label, children }: { label: string; children: ReactNode }): ReactNode {
  return (
    <ul className="rows" aria-label={label}>
      {children}
    </ul>
  );
}

/** One thing of a list: its picture, its name with a line about it, its figures, and what can be done with it. */
export function Row({
  picture,
  name,
  about,
  figures,
  actions,
  marked = false,
}: {
  picture: ReactNode;
  name: ReactNode;
  about: string;
  figures?: ReactNode;
  actions: ReactNode;
  /** The one that is in use. */
  marked?: boolean;
}): ReactNode {
  return (
    <li className={marked ? "row marked" : "row"}>
      {picture}
      <div className="row-text">
        {name}
        <p>{about}</p>
      </div>
      <div className="row-figures">{figures}</div>
      <div className="row-actions">{actions}</div>
    </li>
  );
}
