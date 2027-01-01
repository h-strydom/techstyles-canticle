/* One thing that a map rolled: its picture, with a medal in place of the words. The words show on hover. */
import type { ReactNode } from "react";
import { Hint } from "interface";
import "./roll.css";

const MEDALS = ["", "Bronze", "Silver", "Gold"] as const;

function Medal({ level }: { level: number }): ReactNode {
  return (
    <i className={`medal medal-${level}`} aria-hidden="true">
      {Array.from({ length: level }, (_, bar) => (
        <b key={bar} />
      ))}
    </i>
  );
}

/** An icon of the map card. `medal`: 1 bronze, 2 silver, 3 gold, or 0 for none. */
export function RollSign({ words, medal, art }: { words: string; medal: number; art?: string | undefined }): ReactNode {
  const metal = MEDALS[medal] ?? "";
  return (
    <Hint tip={{ title: words }} label={metal === "" ? words : `${words} (${metal})`} className="roll-sign">
      {art === undefined ? null : <img src={art} alt="" />}
      {metal === "" ? null : <Medal level={medal} />}
    </Hint>
  );
}
