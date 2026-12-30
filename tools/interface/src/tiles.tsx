import type { ReactNode } from "react";
import "./tiles.css";

/** Pictures with a name, to pick one of. They share the height that there is, so nothing scrolls. */
export function Tiles({ label, children }: { label: string; children: ReactNode }): ReactNode {
  return (
    <fieldset className="tiles" aria-label={label}>
      {children}
    </fieldset>
  );
}

export function Tile({
  name,
  picture,
  picked = false,
  faded = false,
  onPick,
  children,
}: {
  name: string;
  picture: ReactNode;
  picked?: boolean;
  /** Not yours yet. It can still be looked at. */
  faded?: boolean;
  onPick: () => void;
  /** What stands below the name, or in a corner of the tile. */
  children?: ReactNode;
}): ReactNode {
  return (
    <button type="button" className={faded ? "tile faded" : "tile"} aria-pressed={picked} onClick={onPick}>
      {picture}
      <span title={name}>{name}</span>
      {children}
    </button>
  );
}
