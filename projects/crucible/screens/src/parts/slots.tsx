import type { ReactNode } from "react";
import { Modifier } from "./modifier.tsx";
import { type ItemLevel, type PieceLevel, Picture, Rarity } from "./rarity.tsx";
import { Slot, type TipText } from "interface";
import "./slots.css";

type Change = { onPick: () => void; fixed?: never } | { fixed: true; onPick?: never };

/** One piece of a civilisation in your build. `picture` is a shield for a bonus, and art for a unit or tech. */
export type PieceSlotProps = Change & {
  name: string;
  detail: string;
  level: PieceLevel;
  picture: { shield: string } | { art: string };
  swapped?: boolean;
  tip: TipText;
};

export function PieceSlot({
  name,
  detail,
  level,
  picture,
  swapped = false,
  tip,
  ...change
}: PieceSlotProps): ReactNode {
  const shown =
    "art" in picture ? (
      <Picture art={picture.art} level={level} />
    ) : (
      <img className="slot-shield" src={picture.shield} alt="" />
    );
  return (
    <Slot height="tall" marked={swapped} picture={shown} tip={tip} {...change}>
      <b>{name}</b>
      <span>{swapped ? `⇄ ${detail}` : detail}</span>
      <Rarity of="piece" level={level} />
    </Slot>
  );
}

/** One of your item slots. */
export type ItemSlotProps = Change & { name: string; level: ItemLevel; art: string; tip: TipText };

export function ItemSlot({ name, level, art, tip, ...change }: ItemSlotProps): ReactNode {
  return (
    <Slot height="short" picture={<Picture art={art} level={level} />} tip={tip} {...change}>
      <b>{name}</b>
      <Rarity of="item" level={level} />
    </Slot>
  );
}

/** One of the places for a Boon of the run: taken, or still to be won. */
export type BoonSlotProps = { boon: { name: string; text: string }; after?: never } | { after: string; boon?: never };

export function BoonSlot({ boon, after }: BoonSlotProps): ReactNode {
  return (
    <span className="boon-slot">
      {boon === undefined ? (
        <span className="boon-open">After {after}</span>
      ) : (
        <Modifier kind="boon" name={boon.name} text={boon.text} />
      )}
    </span>
  );
}
