import { type ReactNode, useState } from "react";
import { Button, Card, Dialog, Difficulty, Frame, Hint, PickCard, Steady, Tip } from "../index.ts";
import type { Entry } from "./entry.ts";

const DIFFICULTY = ["Easiest", "Standard", "Moderate", "Hard", "Hardest", "Extreme"] as const;
const nothing = (): void => undefined;

function ScaleSample({ start }: { start: number }): ReactNode {
  const [at, setAt] = useState(start);
  return <Difficulty label="Difficulty" steps={DIFFICULTY} at={at} onChange={setAt} />;
}

function DialogSample({ mustAnswer, wide }: { mustAnswer: boolean; wide: boolean }): ReactNode {
  const [open, setOpen] = useState(false);
  const close = (): void => setOpen(false);
  const actions = (
    <>
      <Button label="Yes" onPress={close} />
      <Button label="No" look="quiet" onPress={close} />
    </>
  );
  const shared = { title: "A dialog", wide, actions };
  return (
    <>
      <Button label={mustAnswer ? "Ask a question" : "Open a dialog"} look="quiet" onPress={() => setOpen(true)} />
      {open && mustAnswer ? (
        <Dialog {...shared} mustAnswer>
          <p>Escape does not close it. One of the two answers does.</p>
        </Dialog>
      ) : null}
      {open && !mustAnswer ? (
        <Dialog {...shared} onClose={close}>
          <p>One question or one result. Escape closes it.</p>
        </Dialog>
      ) : null}
    </>
  );
}

function FrameSample(): ReactNode {
  const [place, setPlace] = useState("Grand Melee");
  const entry = (label: string, count?: number) => ({
    label,
    current: place === label,
    onOpen: () => setPlace(label),
    ...(count === undefined ? {} : { count }),
  });
  return (
    <div className="sample-frame">
      <Frame
        title="Crucible"
        note="for Age of Empires II"
        entries={[entry("Grand Melee"), entry("The Crucible", 2), { label: "Store", unavailable: "Not open yet" }]}
        foot="The foot of the menu"
      >
        <h2>{place}</h2>
        <p>The screen is drawn here.</p>
      </Frame>
    </div>
  );
}

export const CONTROLS: Entry[] = [
  {
    part: Button,
    use: "Red for the thing to do, parchment for the rest, dashed when it cannot be used, and it says why.",
    states: {
      main: <Button label="Main" onPress={nothing} />,
      quiet: <Button label="Quiet" look="quiet" onPress={nothing} />,
      "the one thing": <Button label="Play this map" look="big" onPress={nothing} />,
      "with a hint": <Button label="Roll again" look="quiet" hint="Free, as often as you like" onPress={nothing} />,
      unavailable: <Button label="Last map" look="quiet" unavailable="There is no map before this one" />,
      "one width for all its words": (
        <Button label="Lock in" sizedFor={["Lock in", "Play battle III", "Cleared"]} onPress={nothing} />
      ),
    },
  },
  {
    part: Card,
    use: "A surface for one subject.",
    states: {
      plain: (
        <Card label="Plain">
          <h3>Plain</h3>
        </Card>
      ),
      next: (
        <Card label="Next battle" tone="next">
          <h3>Next</h3>
        </Card>
      ),
      boss: (
        <Card label="Boss" tone="boss">
          <h3>Boss</h3>
        </Card>
      ),
      ally: (
        <Card label="Your ally" tone="ally">
          <h3>Ally</h3>
        </Card>
      ),
    },
  },
  {
    part: PickCard,
    use: "A card that is picked as a whole.",
    states: {
      "can be picked": (
        <PickCard label="Head start" onPick={nothing}>
          <b>Head start</b>
        </PickCard>
      ),
      unavailable: (
        <PickCard label="Far sight" unavailable>
          <b>Far sight</b>
        </PickCard>
      ),
    },
  },
  {
    part: Dialog,
    use: "Over the whole window. Focus goes to the first action, and back when it closes.",
    states: {
      "can be closed": <DialogSample mustAnswer={false} wide={false} />,
      "must be answered": <DialogSample mustAnswer wide={false} />,
      wide: <DialogSample mustAnswer={false} wide />,
    },
  },
  {
    part: Difficulty,
    use: "Arrows for one step, the bar for a jump. The name keeps the width of the longest.",
    states: {
      lowest: <ScaleSample start={0} />,
      middle: <ScaleSample start={3} />,
      highest: <ScaleSample start={5} />,
    },
  },
  {
    part: Tip,
    use: "On hover and on keyboard focus. Escape hides it.",
    states: {
      "point at it or press Tab": (
        <Tip title="A title" lines={["What it does", "Who it is for"]}>
          {(host) => (
            <button type="button" className="sample-tip" {...host}>
              Point at this
            </button>
          )}
        </Tip>
      ),
    },
  },
  {
    part: Hint,
    use: "Something that is only read, with a tooltip. Tab reaches it.",
    states: {
      "point at it or press Tab": (
        <Hint
          tip={{ title: "Next Crucible run", lines: ["Every third win opens one."] }}
          label="Wins"
          className="sample-marked"
        >
          2 more wins
        </Hint>
      ),
    },
  },
  {
    part: Steady,
    use: "A word in the room of the widest word, so that nothing beside it moves.",
    states: {
      short: (
        <span className="sample-marked">
          <Steady now="Fair" all={["Fair", "Generous"]} />
        </span>
      ),
      long: (
        <span className="sample-marked">
          <Steady now="Generous" all={["Fair", "Generous"]} />
        </span>
      ),
    },
  },
  {
    part: Frame,
    wide: true,
    use: "The side menu and the pane. The open place is lit, and a count stands beside its name.",
    states: { "press an entry": <FrameSample /> },
  },
];
