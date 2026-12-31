/* The achievements, in four tiers side by side. */
import type { ReactNode } from "react";
import type { GoalCard } from "../values.ts";
import { goalArt } from "./art.ts";
import "./goals.css";

const TIERS = ["Easy", "Medium", "Hard", "Extreme"];
const EACH = 6;

function Goal({ one }: { one: GoalCard }): ReactNode {
  const art = goalArt(one.art);
  return (
    <li className={`goal tier-${one.tier}${one.done ? " done" : ""}`}>
      {art === undefined ? <span /> : <img src={art} alt="" />}
      <b>{one.name}</b>
      <span className="goal-done">{one.done ? (one.waits ? "Not in battle yet" : "Done") : ""}</span>
      <span className="goal-text">{one.text}</span>
      <span className="goal-buff">{one.buff}</span>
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
