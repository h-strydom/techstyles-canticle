/* The small signs of Your Civs: the kind of a piece, its versions, the swaps and what can be spent. */
import type { ReactNode } from "react";
import { iconArt } from "../melee/art.ts";
import type { Level, YourCivs } from "../values.ts";

export const LEVELS: Record<Level, string> = { normal: "Normal", improved: "Improved", perfect: "Perfect" };
const ORDER: Level[] = ["normal", "improved", "perfect"];

export function Tag({ kind, name }: { kind: string; name: string }): ReactNode {
  // A place with nothing in it keeps the column and has no sign.
  return name === "" ? <span /> : <span className={`yc-tag ${kind}`}>{name}</span>;
}

/** A diamond for each version that a piece comes in, filled up to the one that it has. */
export function Pips({ tiers, level }: { tiers: readonly Level[]; level: Level }): ReactNode {
  return (
    <span className="yc-pips">
      {tiers.length === 0 ? null : <span className="unseen">{LEVELS[level]}</span>}
      {tiers.map((each) => (
        <i key={each} className={ORDER.indexOf(each) <= ORDER.indexOf(level) ? `${each} on` : each} />
      ))}
    </span>
  );
}

export function Swaps({ yours }: { yours: YourCivs }): ReactNode {
  const { used, limit } = yours;
  const marks = Array.from({ length: limit }, (_, at) => at + 1);
  return (
    <span className="yc-swaps">
      {marks.map((at) => (
        <i key={at} className={at <= used ? "on" : ""} />
      ))}
      {used} of {limit} {limit === 1 ? "swap" : "swaps"} used
    </span>
  );
}

export function Purse({ yours }: { yours: YourCivs }): ReactNode {
  const crown = iconArt("crown");
  return (
    <span className="yc-purse">
      <span>
        {crown === undefined ? "Crowns " : <img src={crown} alt="Crowns" />}
        {yours.crowns}
      </span>
      <span className="yc-shard">
        <span className="unseen">Shards </span>
        {yours.shards}
      </span>
    </span>
  );
}
