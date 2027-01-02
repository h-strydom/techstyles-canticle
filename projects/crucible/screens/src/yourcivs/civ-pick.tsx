/* The civilisation to change, picked on the grid: those that are not yours are faded but can be looked at, and
   those that you changed have a dot. */
import { Choice } from "interface";
import { type ReactNode, useState } from "react";
import type { YourCiv, YourCivs } from "../values.ts";
import { CivGrid, PickInfo } from "./civ-grid.tsx";

function Bonuses({ civ, changes }: { civ: YourCiv; changes: readonly string[] }): ReactNode {
  return (
    <div className="yc-bonuses">
      {changes.length === 0 ? null : (
        <dl>
          <dt>Your changes</dt>
          {changes.map((line) => (
            <dd key={line}>{line}</dd>
          ))}
        </dl>
      )}
      <ul>
        {civ.bonuses.map((line) => (
          <li key={line}>{line}</li>
        ))}
      </ul>
      <dl>
        <dt>Unique units</dt>
        <dd>{civ.units}</dd>
        <dt>Unique techs</dt>
        <dd>{civ.techs}</dd>
        <dt>Team bonus</dt>
        <dd>{civ.team}</dd>
      </dl>
    </div>
  );
}

function marks(civ: YourCiv): "" | "changed" {
  return civ.owned && civ.changed ? "changed" : "";
}

/* What the grid is opened for: its heading, and what the button of the picked civilisation does. */
export interface Asked {
  heading: string;
  action: string;
}

const CHANGE: Asked = { heading: "Choose a civ to change", action: "Change" };

export function CivPick({
  yours,
  asked = CHANGE,
  onPick,
  onBack,
}: {
  yours: YourCivs;
  asked?: Asked;
  onPick: (civ: string) => void;
  onBack: () => void;
}): ReactNode {
  const [name, setName] = useState(yours.civ);
  const civ = yours.civs.find((each) => each.name === name);
  if (civ === undefined) {
    return null;
  }
  return (
    <div className="yc">
      <div className="yc-head">
        <h2>{asked.heading}</h2>
        <p>Any civ you own.</p>
        <Choice look="yc-lockin yc-back yc-end" onPick={onBack}>
          <span className="yc-word">Back</span>
        </Choice>
      </div>
      <div className="yc-starter">
        <CivGrid civs={yours.civs} chosen={civ} onChoose={(next) => setName(next.name)} marks={marks} />
        <PickInfo civ={civ}>
          {civ.owned ? (
            <Choice look="yc-lockin" onPick={() => onPick(civ.name)}>
              <span className="yc-word">
                {asked.action} the {civ.name}
              </span>
            </Choice>
          ) : (
            <p>Not yours yet: unlock it with Shards, in the Store, under Civilisations.</p>
          )}
        </PickInfo>
        <Bonuses civ={civ} changes={civ.name === yours.civ ? yours.changes : []} />
      </div>
    </div>
  );
}
