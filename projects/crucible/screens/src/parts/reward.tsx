import type { ReactNode } from "react";
import crown from "../../../../../borrowed/game-art/icons/crown.webp";
import { Hint, Steady } from "interface";
import "./reward.css";

const WORDS = ["Modest", "Fair", "Good", "Generous", "Rich"] as const;
const BARS = [0, 1, 2, 3, 4] as const;
/* In the units of the drawing: five bars with a gap, rising to the full height. */
const BAR = 23;
const GAP = 3;
const HEIGHT = 32;
const RISE = 0.16;
const LOWEST = 0.06;

function Bars({ fill }: { fill: number }): ReactNode {
  return (
    <svg viewBox={`0 0 ${BARS.length * (BAR + GAP) - GAP} ${HEIGHT}`} preserveAspectRatio="none" aria-hidden="true">
      {BARS.map((bar) => {
        const height = HEIGHT * (1 - RISE * (BARS.length - 1 - bar));
        const place = { x: bar * (BAR + GAP), y: HEIGHT - height, height };
        return (
          <g key={bar}>
            <rect className="estimate-room" width={BAR} {...place} />
            <rect className="estimate-fill" width={BAR * Math.max(0, Math.min(1, fill - bar))} {...place} />
          </g>
        );
      })}
    </svg>
  );
}

/**
 * The reward before a battle: never a figure. `share` runs from 0, the least, to 1, the most. The bars fill
 * without steps, so that every change is seen.
 */
export function Estimate({
  share,
  size = "normal",
  about = [],
}: {
  share: number;
  size?: "normal" | "large";
  /** More lines for the tooltip. */
  about?: readonly string[];
}): ReactNode {
  const fill = Math.max(LOWEST, Math.min(1, share)) * BARS.length;
  const word = WORDS[Math.ceil(fill) - 1] ?? WORDS[0];
  const scale = `From ${WORDS.join(", ").toLowerCase()}`;
  return (
    <Hint
      tip={{ title: `Reward: ${word}`, lines: [scale, ...about] }}
      label={`Reward: ${word}, on a scale from ${WORDS[0]} to ${WORDS[4]}`}
      className={`estimate ${size}`}
    >
      <Bars fill={fill} />
      <span className="estimate-word">
        <Steady now={word} all={WORDS} />
      </span>
    </Hint>
  );
}

export type RewardKind = "glory" | "shard" | "crown" | "item";

const KINDS: Record<RewardKind, { name: string; sign: ReactNode }> = {
  glory: { name: "Glory", sign: <i className="reward-glory" /> },
  shard: { name: "Shards", sign: <i className="reward-shard" /> },
  crown: { name: "Crowns", sign: <img src={crown} alt="" /> },
  item: { name: "A chance of an item", sign: <i className="reward-item" /> },
};

/** What a win can bring, without amounts. */
export function RewardKinds({ kinds }: { kinds: readonly RewardKind[] }): ReactNode {
  return (
    <ul className="rewards">
      {kinds.map((kind) => (
        <li key={kind}>
          {KINDS[kind].sign}
          {KINDS[kind].name}
        </li>
      ))}
    </ul>
  );
}

/** What was paid. A currency has an amount, and an item has a name. */
export type Paid = { kind: Exclude<RewardKind, "item">; amount: number; of?: string } | { kind: "item"; name: string };

/* "1 Crown", and shards say of whom they are. */
function counted({ kind, amount, of }: Exclude<Paid, { kind: "item" }>): string {
  const many = KINDS[kind].name;
  const name = amount === 1 && kind !== "glory" ? many.slice(0, -1) : many;
  return of === undefined ? name : `${name} of the ${of}`;
}

/** The exact pay, for after a win only. */
export function Amounts({ paid }: { paid: readonly Paid[] }): ReactNode {
  return (
    <ul className="rewards amounts">
      {paid.map((one) => (
        <li key={one.kind === "item" ? one.name : `${one.kind} ${one.of ?? ""}`}>
          {KINDS[one.kind].sign}
          {one.kind === "item" ? (
            <b>{one.name}</b>
          ) : (
            <>
              <b>{one.amount}</b>
              {counted(one)}
            </>
          )}
        </li>
      ))}
    </ul>
  );
}
