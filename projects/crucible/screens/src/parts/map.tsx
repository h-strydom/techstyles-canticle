import type { ReactNode } from "react";
import { Hint } from "interface";
import "./map.css";

export interface Goal {
  name: string;
  text: string;
  art: string;
}

/* For a map whose picture is not here: its diamond, drawn, with its name. */
function Drawn({ name }: { name: string }): ReactNode {
  return (
    <svg viewBox="0 0 100 100" aria-hidden="true">
      <path className="map-ground" d="M50 4 96 50 50 96 4 50Z" />
      <text className="map-letters" x="50" y="53">
        {name}
      </text>
    </svg>
  );
}

/** The picture of a map, with the goal of the battle in its top corner. */
export function MapTile({
  name,
  art,
  goal,
  dials = [],
}: {
  name: string;
  /** Its picture. Without one, the diamond is drawn. */
  art?: string | undefined;
  goal?: Goal;
  dials?: readonly string[];
}): ReactNode {
  const lines = [...(goal === undefined ? [] : [`${goal.name}: ${goal.text}`]), ...dials];
  return (
    <Hint tip={{ title: name, lines }} label={name} className="map-tile">
      {art === undefined ? <Drawn name={name} /> : <img src={art} alt="" />}
      {goal === undefined ? null : (
        <span className="map-goal">
          <img src={goal.art} alt="" />
        </span>
      )}
    </Hint>
  );
}

/** What is special about this map: a few words for each dial. It keeps the room of two rows. */
export function Dials({ dials }: { dials: readonly string[] }): ReactNode {
  return (
    <ul className="dials">
      {dials.map((dial) => (
        <li key={dial}>{dial}</li>
      ))}
    </ul>
  );
}
