import {
  Amounts,
  Estimate,
  ForEveryone,
  KindName,
  Marks,
  Modifier,
  NoModifier,
  Purse,
  RewardKinds,
  Sign,
} from "../parts/index.ts";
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
    part: KindName,
    use: "The heading of a group of modifiers.",
    states: {
      global: <KindName kind="global" note="here" />,
      boon: <KindName kind="boon" />,
      curse: <KindName kind="curse" />,
    },
  },
  {
    part: NoModifier,
    use: "Stands where there could be one.",
    states: { "no curse": <NoModifier text="No curse" /> },
  },
  {
    part: ForEveryone,
    wide: true,
    use: "The bar of what is Global.",
    states: {
      "with two": (
        <ForEveryone
          modifiers={[
            { kind: "global", name: "No walls", text: "Nobody can build walls or gates", raises: "a little" },
            { kind: "global", name: "Cheap siege", text: "Siege weapons cost 30% less", raises: "a little" },
          ]}
        />
      ),
      empty: <ForEveryone modifiers={[]} />,
    },
  },
  {
    part: Estimate,
    wide: true,
    use: "Before a battle, never a figure. The bars fill without steps, and the word keeps its width.",
    states: {
      modest: <Estimate share={0} />,
      fair: <Estimate share={0.3} />,
      good: <Estimate share={0.5} />,
      generous: <Estimate share={0.68} />,
      rich: <Estimate share={1} />,
      large: <Estimate share={0.55} size="large" about={["A guess, until enough battles are played"]} />,
    },
  },
  {
    part: RewardKinds,
    use: "What a win can bring, without amounts.",
    states: {
      all: <RewardKinds kinds={["glory", "shard", "crown", "item"]} />,
      "after a loss": <RewardKinds kinds={["glory"]} />,
    },
  },
  {
    part: Amounts,
    use: "The exact pay, after a win.",
    states: {
      "after a win": (
        <Amounts
          paid={[
            { kind: "glory", amount: 340 },
            { kind: "shard", amount: 25, of: "Franks" },
            { kind: "crown", amount: 1 },
            { kind: "item", name: "Padded Jerkin" },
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
