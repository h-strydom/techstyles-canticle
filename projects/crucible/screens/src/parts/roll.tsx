/* One thing that a map rolled: its picture, and on its corner an arrow for more or less than usual, or the medal of
   the ponds: bronze for a few fish, silver for many, gold for a pond full of them. The words show on hover. */
import type { ReactNode } from "react";
import { Badge, Hint } from "interface";
import type { Board } from "../values.ts";
import "./roll.css";

const MEDALS = ["bronze", "silver", "gold"] as const;

type Shown = Pick<Board["signs"][number], "words" | "arrow"> & { medal?: number; art?: string | undefined };

/** An icon of the map card. */
export function RollSign({ words, arrow, medal = 0, art }: Shown): ReactNode {
  const metal = MEDALS[medal - 1];
  return (
    <Hint tip={{ title: words }} label={words} className="roll-sign">
      {art === undefined ? null : <img src={art} alt="" />}
      {arrow === "" ? null : <Badge sign={arrow} tone={arrow === "up" ? "good" : "bad"} corner="bottom" />}
      {metal === undefined ? null : <Badge sign="star" tone={metal} corner="bottom" />}
    </Hint>
  );
}
