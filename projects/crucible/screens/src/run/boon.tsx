/* A boon, as it is picked and as it is held. A wild one is another colour, and says what it takes. */
import type { ReactNode } from "react";
import { Hint, PickCard } from "interface";
import type { RunBoon } from "../values.ts";
import { boonArt } from "./art.ts";

export function Offer({ boon, onPick }: { boon: RunBoon; onPick: () => void }): ReactNode {
  return (
    <PickCard tone={boon.wild ? "dark" : "plain"} onPick={onPick}>
      <img className="boon-art" src={boonArt(boon.art)} alt="" />
      <h3>{boon.name}</h3>
      <p className="boon-gives">{boon.gives}</p>
      {boon.wild ? <p className="boon-costs">{boon.costs}</p> : null}
      <i>{boon.wild ? "Wild" : "Common"}</i>
    </PickCard>
  );
}

export function Held({ boon }: { boon: RunBoon }): ReactNode {
  return (
    <Hint
      tip={{ title: boon.name, lines: boon.wild ? [boon.gives, boon.costs] : [boon.gives] }}
      label={boon.name}
      className={boon.wild ? "boon-held wild" : "boon-held"}
    >
      <img className="boon-art" src={boonArt(boon.art)} alt="" />
      <span>{boon.name}</span>
    </Hint>
  );
}
