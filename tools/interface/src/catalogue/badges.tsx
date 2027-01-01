/* The badge in each of its signs and tones. */
import { Badge } from "../index.ts";
import type { Entry } from "./entry.ts";

export const BADGES: Entry = {
  part: Badge,
  use: "The one small circle for a notice. On a corner of what it is about, or in the line.",
  states: {
    "something new": <Badge sign="new" />,
    "two wait": <Badge sign={2} says="2 things waiting" />,
    "more than it can show": <Badge sign={120} says="120 things waiting" />,
    more: <Badge sign="up" tone="good" />,
    less: <Badge sign="down" tone="bad" />,
    "can be swapped": <Badge sign="swap" />,
    bronze: <Badge sign="star" tone="bronze" />,
    silver: <Badge sign="star" tone="silver" />,
    gold: <Badge sign="star" tone="gold" />,
  },
};
