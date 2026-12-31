import type { ReactNode } from "react";
import { civArt } from "../melee/art.ts";
import type { Figure, Group } from "../values.ts";

function Tile({ name, value, note, art }: Figure): ReactNode {
  const picture = art === "" ? undefined : civArt(art);
  return (
    <div className="figure">
      <dt>{name}</dt>
      <dd>
        {picture === undefined ? null : <img src={picture} alt="" />}
        {value}
      </dd>
      {/* A number that the game did not give is left out. Where it is known to be none, the note says which. */}
      <dd className="figure-note" title={note}>
        {note === "" && value === "" ? "not recorded" : note}
      </dd>
    </div>
  );
}

export function Statistics({ groups }: { groups: readonly Group[] }): ReactNode {
  return (
    <div className="numbers">
      {groups.map(({ title, figures }) => (
        <section key={title} aria-label={title}>
          <h2>{title}</h2>
          <dl>
            {figures.map((figure) => (
              <Tile key={figure.name} {...figure} />
            ))}
          </dl>
        </section>
      ))}
    </div>
  );
}
