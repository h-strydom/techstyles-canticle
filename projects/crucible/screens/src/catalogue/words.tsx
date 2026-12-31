import { Marks, Modifier, OddsBar, PayKinds, Payouts, Purse, Sign, Strip } from "../parts/index.ts";
import { ART } from "./art.ts";
import type { Entry } from "interface/catalogue";

const LONG = "A name that is far too long for the room that a chip has beside a shield";

export const WORDS: Entry[] = [
  {
    part: Modifier,
    wide: true,
    use: "Global is for everyone, a Boon is yours, a Curse sits on one enemy and makes it stronger.",
    states: {
      global: <Modifier kind="global" name="High resources" text="Everyone starts with full stores" lowers="plainly" />,
      "global with no effect on the reward": <Modifier kind="global" name="No trees" text="Wood is what you have" />,
      boon: <Modifier kind="boon" name="Head start" text="You start with three more Villagers" lowers="a lot" />,
      curse: <Modifier kind="curse" name="Horde" text="Its army costs 40% less" on="Goths" raises="a lot" />,
      "a long name": (
        <span className="sample-narrow">
          <Modifier kind="curse" name={LONG} text={LONG} on="Goths" />
        </span>
      ),
    },
  },
  {
    part: Sign,
    use: "A globe, a shield and a skull.",
    states: {
      global: <Sign kind="global" />,
      boon: <Sign kind="boon" />,
      curse: <Sign kind="curse" />,
    },
  },
  {
    part: PayKinds,
    wide: true,
    use: "What a fallen enemy can pay, as tiles of one size.",
    states: {
      "three kinds": (
        <PayKinds
          kinds={[
            { kind: "glory", name: "Glory" },
            { kind: "shard", name: "Shards" },
            { kind: "item", name: "Item", tip: "Your next win surely brings one." },
          ]}
        />
      ),
    },
  },
  {
    part: OddsBar,
    wide: true,
    use: "How often each kind comes. No figure: its label says it in words.",
    states: {
      "mostly Glory": (
        <OddsBar
          label="Most often Glory, then Shards, then an item"
          shares={[
            { kind: "glory", weight: 50 },
            { kind: "shard", weight: 40 },
            { kind: "item", weight: 10 },
          ]}
        />
      ),
    },
  },
  {
    part: Strip,
    wide: true,
    use: "Things of one kind side by side, all of one size.",
    states: {
      two: (
        <Strip label="For everyone">
          <li>
            <Modifier kind="global" name="High resources" text="Everybody starts with more" />
          </li>
          <li>
            <Modifier kind="global" name={LONG} text={LONG} />
          </li>
        </Strip>
      ),
    },
  },
  {
    part: Payouts,
    wide: true,
    use: "After a battle only: each fallen enemy with what he paid, then what the win added.",
    states: {
      "a win": (
        <Payouts
          rows={[
            {
              who: "Franks fell",
              enemy: { name: "Franks", art: ART.franks },
              paid: { kind: "glory", amount: 30, name: "Glory" },
            },
            {
              who: "Goths fell",
              enemy: { name: "Goths", art: ART.goths },
              paid: { kind: "shard", amount: 7, name: "Goth Shards" },
            },
            { who: "For the win", paid: { kind: "item", name: "Padded Jerkin" } },
            { who: "And once more", paid: { kind: "crown", amount: 1, name: "Crown" } },
          ]}
        />
      ),
    },
  },
  {
    part: Purse,
    use: "What a player has. Each figure keeps its column.",
    states: {
      nothing: <Purse glory={0} shards={0} crowns={0} />,
      much: <Purse glory={12480} shards={1600} crowns={70} />,
    },
  },
  {
    part: Marks,
    use: "Wins toward the next run, or swaps used.",
    states: {
      none: <Marks count={0} of={3} what="wins" />,
      "one win": <Marks count={1} of={3} what="wins" />,
      "two swaps": <Marks count={2} of={3} what="swaps used" />,
      full: <Marks count={3} of={3} what="wins" />,
    },
  },
];
