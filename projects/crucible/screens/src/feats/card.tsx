import type { ReactNode } from "react";
import { Badge, Blocks, Choice, Meter } from "interface";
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

function Pay({ one }: { one: FeatCard }): ReactNode {
  return (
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
  );
}

/** The star on a corner asks for a click. What was claimed is green and carries none. */
export function Star({ due, done }: { due: boolean; done: boolean }): ReactNode {
  if (due) {
    return <Badge sign="star" corner="top" says="To claim" />;
  }
  return done ? <span className="unseen">Done</span> : null;
}

/** One feat. While its reward waits, the whole card is lit, and a click anywhere on it takes the reward. */
export function Card({ one, claim }: { one: FeatCard; claim: (feat: string) => void }): ReactNode {
  return (
    <li className={one.due ? "feat feat-due" : one.pays === 0 ? "feat feat-done" : "feat"}>
      <Star due={one.due} done={false} />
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
      <Pay one={one} />
      <span className="feat-text">{one.text}</span>
      <Meter className="feat-bar" value={Math.min(one.have, one.need)} max={one.need} />
      <span className="feat-count">{`${one.have.toLocaleString("en")} of ${one.need.toLocaleString("en")}`}</span>
      {one.due ? (
        <Choice look="feat-claim" label={`Claim the reward of ${one.name}`} onPick={() => claim(one.id)}>
          {null}
        </Choice>
      ) : null}
    </li>
  );
}
