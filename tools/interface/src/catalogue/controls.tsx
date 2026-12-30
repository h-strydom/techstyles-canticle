import { type ReactNode, useState } from "react";
import {
  Button,
  Card,
  Choice,
  Dialog,
  Frame,
  Hint,
  PickCard,
  Slot,
  Steady,
  Stepper,
  Tile,
  Tiles,
  Tip,
} from "../index.ts";
import type { Entry } from "./entry.ts";

const SCALE = ["Lowest", "Low", "Middle", "High", "Higher", "Highest"] as const;
const nothing = (): void => undefined;

function ScaleSample({ start }: { start: number }): ReactNode {
  const [at, setAt] = useState(start);
  return <Stepper label="Scale" steps={SCALE} at={at} onChange={setAt} />;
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

const LONG = "A place with a name that is far too long for the menu";

function FrameSample(): ReactNode {
  const [place, setPlace] = useState("First place");
  const entry = (label: string, waiting?: number) => ({
    label,
    current: place === label,
    onOpen: () => setPlace(label),
    ...(waiting === undefined ? {} : { count: { number: waiting, of: "things waiting" } }),
  });
  return (
    <div className="sample-frame">
      <Frame
        title="Title"
        note="a note under it"
        entries={[
          entry("First place"),
          entry("Second", 2),
          entry(LONG, 120),
          { label: "Closed", unavailable: "Not open yet" },
        ]}
        foot="The foot of the menu"
      >
        <h2>{place}</h2>
        <p>The screen is drawn here.</p>
      </Frame>
    </div>
  );
}

const CONTROLS: Entry[] = [
  {
    part: Tiles,
    use: "A grid of pictures that shares the height there is.",
    states: {
      "two by one": (
        <Tiles label="Things" shape="2x1">
          <Tile name="One" picture={null} onPick={nothing} />
          <Tile name="Two" picture={null} onPick={nothing} />
        </Tiles>
      ),
    },
  },
  {
    part: Tile,
    use: "A picture with its name. One of them is picked.",
    states: {
      plain: <Tile name="A name" picture={null} onPick={nothing} />,
      picked: <Tile name="Picked" picture={null} picked onPick={nothing} />,
      "not yours": <Tile name="Not yours" picture={null} faded onPick={nothing} />,
    },
  },
  {
    part: Choice,
    use: "A whole block is the button. The screen that uses it gives it its look.",
    states: {
      plain: (
        <Choice look="plain" onPick={nothing}>
          A choice
        </Choice>
      ),
      chosen: (
        <Choice look="plain" chosen onPick={nothing}>
          Chosen
        </Choice>
      ),
      "cannot be used": (
        <Choice look="plain" off onPick={nothing}>
          Not open yet
        </Choice>
      ),
    },
  },
  {
    part: Button,
    use: "Red for the thing to do, parchment for the rest, dashed when it cannot be used, and it says why.",
    states: {
      main: <Button label="Main" onPress={nothing} />,
      quiet: <Button label="Quiet" look="quiet" onPress={nothing} />,
      "the one thing": <Button label="The one thing" look="big" onPress={nothing} />,
      "with a hint": <Button label="With a hint" look="quiet" hint="What it does" onPress={nothing} />,
      unavailable: <Button label="Unavailable" look="quiet" unavailable="Why it cannot be used" />,
      "one width for all its words": (
        <Button label="Short" sizedFor={["Short", "A much longer label"]} onPress={nothing} />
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
      marked: (
        <Card label="Marked" tone="marked">
          <h3>Marked</h3>
        </Card>
      ),
      dark: (
        <Card label="Dark" tone="dark">
          <h3>Dark</h3>
        </Card>
      ),
      cool: (
        <Card label="Cool" tone="cool">
          <h3>Cool</h3>
        </Card>
      ),
    },
  },
  {
    part: PickCard,
    use: "A card that is picked as a whole.",
    states: {
      "can be picked": (
        <PickCard onPick={nothing}>
          <b>Pick me</b>
        </PickCard>
      ),
      unavailable: (
        <PickCard unavailable="Already taken">
          <b>Taken</b>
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
    part: Stepper,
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
        <Hint tip={{ title: "A title", lines: ["What it says"] }} label="A figure" className="sample-marked">
          Read this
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
          <Steady now="Short" all={["Short", "Much longer"]} />
        </span>
      ),
      long: (
        <span className="sample-marked">
          <Steady now="Much longer" all={["Short", "Much longer"]} />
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
  {
    part: Slot,
    wide: true,
    use: "A place for one thing of yours: a picture and its lines. Fixed, it says why.",
    states: {
      tall: (
        <Slot height="tall" picture={<span className="sample-picture" />} tip={{ title: "Tall" }} onPick={nothing}>
          <b>Three lines</b>
          <span>A detail</span>
          <span>A level</span>
        </Slot>
      ),
      marked: (
        <Slot
          height="tall"
          marked
          picture={<span className="sample-picture" />}
          tip={{ title: "Marked" }}
          onPick={nothing}
        >
          <b>Changed</b>
          <span>A detail</span>
        </Slot>
      ),
      "fixed, with a long name": (
        <span className="sample-narrow">
          <Slot height="short" picture={<span className="sample-picture" />} tip={{ title: "Fixed" }} fixed>
            <b>A name that is far too long for its slot</b>
          </Slot>
        </span>
      ),
    },
  },
];

export const SHARED: Record<string, Entry[]> = { Controls: CONTROLS };
