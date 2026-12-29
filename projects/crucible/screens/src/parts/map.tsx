import type { ReactNode } from "react";
import { Hint } from "interface";
import "./map.css";

export interface Goal {
  name: string;
  text: string;
  art: string;
}

/** The picture of a map, with the goal of the battle in its top corner. */
export function MapTile({
  name,
  art,
  goal,
  dials = [],
}: {
  name: string;
  art: string;
  goal?: Goal;
  dials?: readonly string[];
}): ReactNode {
  const lines = [...(goal === undefined ? [] : [`${goal.name}: ${goal.text}`]), ...dials];
  return (
    <Hint tip={{ title: name, lines }} label={name} className="map-tile">
      <img src={art} alt="" />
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
