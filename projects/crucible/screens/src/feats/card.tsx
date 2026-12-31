import type { ReactNode } from "react";
import { Blocks, Meter } from "interface";
import { civArt } from "../melee/art.ts";
import { Emblem } from "../parts/index.ts";
import type { FeatCard } from "../values.ts";
import { featArt } from "./art.ts";
import "../parts/reward.css";

function Picture({ one }: { one: FeatCard }): ReactNode {
  if (one.sign === "shard") {
    return <Emblem name={one.name} art={civArt(one.art)} />;
  }
  const art = featArt(one.art);
  return art === undefined ? <span /> : <img src={art} alt="" />;
}

export function Card({ one }: { one: FeatCard }): ReactNode {
  return (
    <li className="feat">
      <span className="feat-side">
        <span className="feat-picture">
          <Picture one={one} />
        </span>
        <Blocks
          className="feat-levels"
          filled={one.reached}
          total={one.levels}
          label={`${one.reached} of ${one.levels} levels`}
        />
      </span>
      <b>{one.name}</b>
      <span className="feat-pay">
        {one.pays === 0 ? (
          "Done"
        ) : (
          <>
            <i className={`reward-${one.sign}`} />
            {one.pays.toLocaleString("en")}
          </>
        )}
      </span>
      <span className="feat-text">{one.text}</span>
      <Meter className="feat-bar" value={Math.min(one.have, one.need)} max={one.need} />
      <span className="feat-count">{`${one.have.toLocaleString("en")} of ${one.need.toLocaleString("en")}`}</span>
    </li>
  );
}
