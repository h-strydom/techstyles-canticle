import type { ReactNode } from "react";
import "./rarity.css";

export type PieceLevel = "normal" | "improved" | "perfect";
export type ItemLevel = "normal" | "magic" | "rare" | "epic" | "legendary" | "unique";

/* The name, the diamonds that are filled, and all of them. */
type Mark = readonly [string, number, number];
const PIECES: Record<PieceLevel, Mark> = {
  normal: ["Normal", 1, 3],
  improved: ["Improved", 2, 3],
  perfect: ["Perfect", 3, 3],
};
const ITEMS: Record<ItemLevel, Mark> = {
  normal: ["Normal", 1, 5],
  magic: ["Magic", 2, 5],
  rare: ["Rare", 3, 5],
  epic: ["Epic", 4, 5],
  legendary: ["Legendary", 5, 5],
  unique: ["Unique", 1, 1],
};

/** Pieces come in three levels, items in five and unique. Diamonds say how far up, the word says what. */
export type RarityProps = { of: "piece"; level: PieceLevel } | { of: "item"; level: ItemLevel };

export function Rarity(props: RarityProps): ReactNode {
  const [name, filled, all] = props.of === "piece" ? PIECES[props.level] : ITEMS[props.level];
  return (
    <span className={`rarity level-${props.level}`}>
      {Array.from({ length: all }, (_, pip) => (
        <i key={pip} className={pip < filled ? "on" : ""} />
      ))}
      {name}
    </span>
  );
}

/** A picture in the frame of its level: an item, a unit of its own or a technology. */
export function Picture({
  art,
  level,
  alt = "",
}: {
  art: string;
  level: PieceLevel | ItemLevel;
  alt?: string;
}): ReactNode {
  return (
    <span className={`picture level-${level}`}>
      <img src={art} alt={alt} />
    </span>
  );
}
