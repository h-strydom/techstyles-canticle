import type { ReactNode } from "react";
import { Card } from "../index.ts";
import "../base.css";
import "./catalogue.css";
import { CONTROLS } from "./controls.tsx";
import type { Entry } from "./entry.ts";
import { PIECES } from "./pieces.tsx";
import { WORDS } from "./words.tsx";

const GROUPS: Record<string, Entry[]> = { Controls: CONTROLS, "Words and figures": WORDS, "Pieces and maps": PIECES };

function Part({ part, use, wide = false, states }: Entry): ReactNode {
  return (
    <div className={wide ? "entry wide" : "entry"}>
      <Card label={part.name}>
        <h3>{part.name}</h3>
        <ul className="states">
          {Object.entries(states).map(([state, show]) => (
            <li key={state} className="state">
              <small>{state}</small>
              {show}
            </li>
          ))}
        </ul>
        <p>{use}</p>
      </Card>
    </div>
  );
}

/** Every shared part in every state. The names and numbers are samples. */
export function Catalogue(): ReactNode {
  return (
    <div className="catalogue">
      <h2>Crucible: the parts</h2>
      {Object.entries(GROUPS).map(([group, entries]) => (
        <section key={group} aria-label={group}>
          <h3>{group}</h3>
          <div className="entries">
            {entries.map((entry) => (
              <Part key={entry.part.name} {...entry} />
            ))}
          </div>
        </section>
      ))}
      <footer>
        Age of Empires II: Definitive Edition © Microsoft Corporation. Canticle was created under Microsoft's{" "}
        <a href="https://www.xbox.com/en-US/developers/rules">Game Content Usage Rules</a> using assets from Age of
        Empires II, and it is not endorsed by or affiliated with Microsoft.
      </footer>
    </div>
  );
}
