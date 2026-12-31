import type { ReactNode } from "react";
import { Meter } from "interface";
import "./shard-bar.css";

/** How far Shards reach toward a price, as a bar. It only shows: the figures stand elsewhere. */
export function ShardBar({
  toward,
  cost,
  ready = false,
  owned = false,
}: {
  toward: number;
  cost: number;
  ready?: boolean;
  owned?: boolean;
}): ReactNode {
  const state = owned ? " owned" : ready ? " ready" : "";
  return <Meter className={`shard-bar${state}`} value={toward} max={cost} />;
}
