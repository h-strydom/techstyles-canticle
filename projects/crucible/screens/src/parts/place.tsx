import type { ReactNode } from "react";
import { Shield } from "./shield.tsx";
import "./place.css";

/**
 * The place of one player at a table: shield, name, a word about him, and under a line what only he gets.
 * Places of one table are all one size.
 */
export function PlaceCard({
  name,
  note,
  art,
  mine = false,
  children,
}: {
  name: string;
  note: string;
  art?: string | undefined;
  /** Your own place. */
  mine?: boolean;
  children?: ReactNode;
}): ReactNode {
  return (
    <section className={mine ? "place mine" : "place"} aria-label={`${note}: ${name}`}>
      <header>
        <Shield civilisation={name} art={art} size="large" />
        <div>
          <h3 title={name}>{name}</h3>
          <p>{note}</p>
        </div>
      </header>
      <div className="place-mods">{children}</div>
    </section>
  );
}

/** A place that nobody has in this battle. */
export function EmptyPlace(): ReactNode {
  return <div className="place empty" aria-hidden="true" />;
}
