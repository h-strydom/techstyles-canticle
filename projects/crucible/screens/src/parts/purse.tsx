import type { ReactNode } from "react";
import crown from "../../../../../borrowed/game-art/icons/crown.webp";
import { Hint } from "interface";
import "./reward.css";
import "./purse.css";

/** What a player has. Every figure keeps its room, so that rows line up. */
export function Purse({ glory, shards, crowns }: { glory: number; shards: number; crowns: number }): ReactNode {
  const all = [
    { name: "Glory", number: glory, sign: <i className="reward-glory" /> },
    { name: "Shards", number: shards, sign: <i className="reward-shard" /> },
    { name: "Crowns", number: crowns, sign: <img src={crown} alt="" /> },
  ];
  return (
    <span className="purse">
      {all.map(({ name, number, sign }) => (
        <Hint key={name} tip={{ title: name }} label={`${number} ${name}`} className="purse-one">
          {sign}
          <b>{number.toLocaleString("en")}</b>
        </Hint>
      ))}
    </span>
  );
}
