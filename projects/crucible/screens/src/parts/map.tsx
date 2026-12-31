import type { ReactNode } from "react";
import "./map.css";

/* For a map whose picture is not here: its diamond, drawn, with its name. */
function Drawn({ name }: { name: string }): ReactNode {
  return (
    <svg className="map-picture" viewBox="0 0 100 100" role="img" aria-label={name}>
      <path className="map-ground" d="M50 4 96 50 50 96 4 50Z" />
      <text className="map-letters" x="50" y="53">
        {name}
      </text>
    </svg>
  );
}

/** The picture of a map. */
export function MapPicture({
  name,
  art,
}: {
  name: string;
  /** Its picture. Without one, the diamond is drawn. */
  art?: string | undefined;
}): ReactNode {
  return art === undefined ? <Drawn name={name} /> : <img className="map-picture" src={art} alt={name} />;
}
