/* Every civilisation in a grid of 8 by 7, the chosen one lit, with its pick box beside it. */
import { Tile, Tiles } from "interface";
import type { ReactNode } from "react";
import { civArt } from "../melee/art.ts";
import { Emblem } from "../parts/index.ts";
import type { CivCard } from "../values.ts";

/** `marks` says what else a civilisation is: `faded` is not yours, `has` is that of the piece in place, `changed`
 * is one that you changed. */
export function CivGrid({
  civs,
  chosen,
  onChoose,
  marks,
}: {
  civs: readonly CivCard[];
  chosen: CivCard;
  onChoose: (civ: CivCard) => void;
  marks: (civ: CivCard) => "" | "has" | "changed";
}): ReactNode {
  return (
    <Tiles label="Civilisations" shape="8x7">
      {civs.map((civ) => (
        <Tile
          key={civ.name}
          name={civ.name}
          picked={civ.name === chosen.name}
          faded={!civ.owned}
          onPick={() => onChoose(civ)}
          picture={
            <i className={`yc-emblem ${marks(civ)}`}>
              <Emblem name={civ.name} art={civArt(civ.art)} />
            </i>
          }
        />
      ))}
    </Tiles>
  );
}

/** The chosen civilisation: its emblem and name, and what locks it in. */
export function PickInfo({ civ, children }: { civ: CivCard; children: ReactNode }): ReactNode {
  return (
    <div className="yc-pickinfo">
      <i className="yc-emblem">
        <Emblem name={civ.name} art={civArt(civ.art)} />
      </i>
      <h3>{civ.name}</h3>
      {children}
    </div>
  );
}
