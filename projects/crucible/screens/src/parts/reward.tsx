import type { ReactNode } from "react";
import crown from "../../../../../borrowed/game-art/icons/crown.webp";
import { Hint } from "interface";
import { Emblem } from "./shield.tsx";
import { Strip } from "./strip.tsx";
import "./reward.css";

export type RewardKind = "glory" | "shard" | "crown" | "item";

const KINDS: Record<RewardKind, { name: string; sign: ReactNode }> = {
  glory: { name: "Glory", sign: <i className="reward-glory" /> },
  shard: { name: "Shards", sign: <i className="reward-shard" /> },
  crown: { name: "Crowns", sign: <img src={crown} alt="" /> },
  item: { name: "Item", sign: <i className="reward-item" /> },
};

/* A tile of a kind. With more to know about it, it has a tooltip. */
function Kind({ kind, name, tip }: { kind: RewardKind; name: string; tip: string }): ReactNode {
  const shown = (
    <>
      {KINDS[kind].sign}
      <span className="pay-name">{name}</span>
    </>
  );
  return (
    <li className="pay-kind">
      {tip === "" ? (
        shown
      ) : (
        <Hint tip={{ title: name, lines: [tip] }} label={`${name}: ${tip}`} className="pay-more">
          {shown}
        </Hint>
      )}
    </li>
  );
}

/** The kinds that a fallen enemy can pay, without amounts. */
export function PayKinds({ kinds }: { kinds: readonly { kind: RewardKind; name: string; tip?: string }[] }): ReactNode {
  return (
    <Strip label="Kinds of reward">
      {kinds.map(({ kind, name, tip = "" }) => (
        <Kind key={kind} kind={kind} name={name} tip={tip} />
      ))}
    </Strip>
  );
}

/** What was paid. A currency has an amount and a name, and an item has a name only. */
export type Paid = { kind: Exclude<RewardKind, "item">; amount: number; name: string } | { kind: "item"; name: string };

/** One line of what was paid: who or what for, and what. */
export interface Payout {
  who: string;
  /** The enemy who fell. Without one, the line came on top. */
  enemy?: { name: string; art: string | undefined };
  paid: Paid;
}

/** The exact pay, for after a battle only. One line each, and the columns line up. */
export function Payouts({ rows }: { rows: readonly Payout[] }): ReactNode {
  return (
    <ul className="payouts">
      {rows.map(({ who, enemy, paid }, index) => (
        // Two enemies can be of one civilisation, and two draws can be alike. The rows never move.
        <li key={`${index} ${who}`} className={enemy === undefined ? "on-top" : ""}>
          {enemy === undefined ? (
            <span className="payout-star" aria-hidden="true">
              ★
            </span>
          ) : (
            <span className="payout-art">
              <Emblem name={enemy.name} art={enemy.art} />
            </span>
          )}
          <span className="payout-who">{who}</span>
          {KINDS[paid.kind].sign}
          <b className="payout-what">{paid.kind === "item" ? paid.name : `${paid.amount} ${paid.name}`}</b>
        </li>
      ))}
    </ul>
  );
}
