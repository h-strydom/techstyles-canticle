/* The achievements, in four tiers side by side. */
import type { ReactNode } from "react";
import { Hint } from "interface";
import type { GoalCard } from "../values.ts";
import { goalArt } from "./art.ts";
import "./goals.css";

const TIERS = ["Easy", "Medium", "Hard", "Extreme"];
const EACH = 6;
const UNSEEN = "A match must show this buff first";

function Goal({ one }: { one: GoalCard }): ReactNode {
  const art = goalArt(one.art);
  return (
    <li className={`goal tier-${one.tier}${one.done ? " done" : ""}`}>
      {art === undefined ? <span /> : <img src={art} alt="" />}
      <b>{one.name}</b>
      <span className="goal-text">{one.text}</span>
      {one.waits ? (
        <Hint tip={{ title: UNSEEN }} label={`${one.buff}. ${UNSEEN}`} className="goal-buff">
          {one.buff}
        </Hint>
      ) : (
        <span className="goal-buff">{one.buff}</span>
      )}
      <span className="goal-done">{one.done ? "Done" : ""}</span>
    </li>
  );
}

export function Goals({ goals }: { goals: readonly GoalCard[] }): ReactNode {
  const tiers = TIERS.map((_, at) => goals.filter((one) => one.tier === at));
  return (
    <>
      <div className="tiers">
        {TIERS.map((tier, at) => (
          <h2 key={tier}>
            {tier}
            <span>{`${(tiers[at] ?? []).filter((one) => one.done).length} of ${(tiers[at] ?? []).length}`}</span>
          </h2>
        ))}
      </div>
      <ul className="goals">
        {Array.from({ length: EACH * TIERS.length }, (_, at) => {
          const one = tiers[at % TIERS.length]?.[Math.floor(at / TIERS.length)];
          return one === undefined ? <li key={at} className="no-goal" /> : <Goal key={one.name} one={one} />;
        })}
      </ul>
    </>
  );
}
