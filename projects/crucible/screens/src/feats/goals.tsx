/* The achievements, in four tiers side by side. */
import type { ReactNode } from "react";
import { Choice } from "interface";
import type { GoalCard } from "../values.ts";
import { goalArt } from "./art.ts";
import { Star } from "./card.tsx";
import "./goals.css";

const TIERS = ["Easy", "Medium", "Hard", "Extreme"];
const LEAST = 6;

interface GoalsProps {
  goals: readonly GoalCard[];
  claim: (goal: string) => void;
}

const stateOf = (one: GoalCard): string => (one.due ? " goal-due" : one.done ? " done" : "");

/* One that was met is lit until a click anywhere on it takes its buff. */
function Goal({ one, claim }: { one: GoalCard; claim: GoalsProps["claim"] }): ReactNode {
  const art = goalArt(one.art);
  return (
    <li className={`goal tier-${one.tier}${stateOf(one)}`}>
      {art === undefined ? <span /> : <img src={art} alt="" />}
      <b>{one.name}</b>
      <span className="goal-text">{one.text}</span>
      <span className="goal-buff">{one.buff}</span>
      <Star due={one.due} done={one.done} />
      {one.due ? (
        <Choice look="goal-claim" label={`Claim ${one.name}`} onPick={() => claim(one.id)}>
          {null}
        </Choice>
      ) : null}
    </li>
  );
}

export function Goals({ goals, claim }: GoalsProps): ReactNode {
  const tiers = TIERS.map((_, at) => goals.filter((one) => one.tier === at));
  const rows = Math.max(LEAST, ...tiers.map((each) => each.length));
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
      <ul className={rows > LEAST ? "goals goals-long" : "goals"}>
        {Array.from({ length: rows * TIERS.length }, (_, at) => {
          const one = tiers[at % TIERS.length]?.[Math.floor(at / TIERS.length)];
          return one === undefined ? (
            <li key={at} className="no-goal" />
          ) : (
            <Goal key={one.id} one={one} claim={claim} />
          );
        })}
      </ul>
    </>
  );
}
