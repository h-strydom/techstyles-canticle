import type { ReactNode } from "react";
import "./odds.css";

/* In the units of the drawing: the whole bar, and the gap between two parts. */
const WIDTH = 1000;
const GAP = 6;

/** How often each kind comes, as parts of one bar. No figure: `label` says it in words. */
export function OddsBar({
  shares,
  label,
}: {
  shares: readonly { kind: "glory" | "shard" | "crown" | "item"; weight: number }[];
  label: string;
}): ReactNode {
  const all = shares.reduce((sum, share) => sum + share.weight, 0);
  const before = (index: number): number => shares.slice(0, index).reduce((sum, share) => sum + share.weight, 0);
  return (
    <svg className="odds" viewBox={`0 0 ${WIDTH} 10`} preserveAspectRatio="none" role="img" aria-label={label}>
      {shares.map(({ kind, weight }, index) => (
        <rect
          key={kind}
          className={`odds-${kind}`}
          x={(WIDTH * before(index)) / all}
          width={Math.max(0, (WIDTH * weight) / all - GAP)}
          height="10"
        />
      ))}
    </svg>
  );
}
