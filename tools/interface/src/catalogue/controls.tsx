import { type ReactNode, useState } from "react";
import {
  Blocks,
  Button,
  Card,
  Choice,
  Dialog,
  Facts,
  Frame,
  Heading,
  Hint,
  Meter,
  NameField,
  PasteBox,
  Pager,
  PickCard,
  Row,
  Rows,
  Shelves,
  Slot,
  Steady,
  Stepper,
  Tabs,
  Tile,
  Tiles,
  Tip,
  Ware,
} from "../index.ts";
import { BADGES } from "./badges.tsx";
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

function NameSample({ start }: { start: string }): ReactNode {
  const [name, setName] = useState(start);
  return <NameField label="Name of the sample" name={name} onName={setName} />;
}

function PasteSample(): ReactNode {
  const [text, setText] = useState("");
  return (
    <PasteBox
      label="A long text"
      placeholder="Paste it, or drop its file"
      text={text}
      onText={setText}
      onFile={(file) => setText(file.name)}
    />
  );
}

function RowSample({ marked, name }: { marked: boolean; name: string }): ReactNode {
  return (
    <Row
      marked={marked}
      picture={<span className="sample-picture" />}
      name={<NameSample start={name} />}
      about="One line about it, which is cut when it is too long for its row"
      figures={<b>12</b>}
      actions={<Button label="Use" look="quiet" onPress={nothing} />}
    />
  );
}

function TilesSample(): ReactNode {
  const [picked, setPicked] = useState("First");
  return (
    <Tiles label="Sample tiles" shape="8x7">
      {["First", "Second", "A name that is too long for its tile"].map((name) => (
        <Tile
          key={name}
          name={name}
          picture={<span className="sample-picture" />}
          picked={name === picked}
          onPick={() => setPicked(name)}
        />
      ))}
    </Tiles>
  );
}

const PICTURE = "data:image/gif;base64,R0lGODlhAQABAAAAACw=";

const ware = (name: string, picked: boolean, dim = false): ReactNode => (
  <Ware
    key={name}
    art={PICTURE}
    name={name}
    corner={<b>60</b>}
    line="One line about what it gives"
    foot="Level 2"
    picked={picked}
    dim={dim}
    onPick={nothing}
  />
);

function PagerSample(): ReactNode {
  const [page, setPage] = useState(0);
  return <Pager page={page} pages={3} onPage={setPage} />;
}

function TabsSample(): ReactNode {
  const [open, setOpen] = useState("first");
  const tabs = [
    { id: "first", name: "The first" },
    { id: "second", name: "The second" },
  ];
  return <Tabs label="Sample tabs" tabs={tabs} open={open} onOpen={setOpen} />;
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
          { ...entry("Not opened yet"), fresh: true },
          { label: "Closed", unavailable: "Not open yet" },
        ]}
        last={{ label: "Apart", onOpen: nothing }}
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
    wide: true,
    use: "A grid of pictures that shares the height there is.",
    states: {
      "eight in a row, one picked": <TilesSample />,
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
    wide: true,
    use: "A picture with its name. One of them is picked, and a faded one is not yours yet. It stands in Tiles.",
    states: {
      plain: <Tile name="A name" picture={null} onPick={nothing} />,
      picked: <Tile name="Picked" picture={null} picked onPick={nothing} />,
      faded: (
        <Tiles label="A faded tile" shape="2x1">
          <Tile name="Not yours" picture={<span className="sample-picture" />} faded onPick={nothing}>
            <b>Below the name</b>
          </Tile>
        </Tiles>
      ),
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
  BADGES,
  {
    part: Blocks,
    use: "Levels of one thing, a block for each. A screen gives the filled ones its colour.",
    states: {
      "three of four": <Blocks className="sample-meter" filled={3} total={4} label="3 of 4" />,
      "none of twelve": <Blocks className="sample-meter" filled={0} total={12} label="0 of 12" />,
    },
  },
  {
    part: Meter,
    use: "How far one number reaches toward another. A screen gives it its colour.",
    states: {
      "part of the way": <Meter className="sample-meter" value={2} max={5} />,
      full: <Meter className="sample-meter" value={5} max={5} />,
    },
  },
  {
    part: Facts,
    use: "Short facts under small headings.",
    states: {
      "two groups": (
        <Facts
          groups={[
            { title: "One heading", lines: ["A first fact", "A second fact"] },
            { title: "Another", lines: ["One fact alone"] },
          ]}
        />
      ),
    },
  },
  {
    part: Heading,
    wide: true,
    use: "The top of a screen: its name, one line about it, and what can be done with all of it.",
    states: {
      "a name alone": <Heading title="Name" />,
      "with a line and a button": (
        <Heading title="Name" about="One line about the screen.">
          <Button label="For all of it" look="quiet" onPress={nothing} />
        </Heading>
      ),
    },
  },
  {
    part: NameField,
    use: "A name that is changed where it stands. Enter or leaving keeps it, Escape brings the old one back.",
    states: {
      short: <NameSample start="A name" />,
      "too long for it": <NameSample start="A name that is far too long" />,
    },
  },
  {
    part: PasteBox,
    wide: true,
    use: "One line that takes a long text, or a file dropped anywhere in the window.",
    states: { empty: <PasteSample /> },
  },
  {
    part: Rows,
    wide: true,
    use: "Things of one kind under each other, whose columns line up.",
    states: {
      "two rows": (
        <Rows label="Sample rows">
          <RowSample marked name="The one in use" />
          <RowSample marked={false} name="Another" />
        </Rows>
      ),
    },
  },
  {
    part: Row,
    wide: true,
    use: "A picture, a name with a line about it, figures and buttons. It stands in Rows.",
    states: {
      marked: (
        <Rows label="A marked row">
          <RowSample marked name="Marked" />
        </Rows>
      ),
    },
  },
  {
    part: Tabs,
    wide: true,
    use: "Two or more lists in one place. The arrow keys go from one to the next.",
    states: { "two lists": <TabsSample /> },
  },
  {
    part: Pager,
    wide: true,
    use: "Turns the pages of a list. It keeps its place when there is one page only.",
    states: { "three pages": <PagerSample />, "one page": <Pager page={0} pages={1} onPage={nothing} /> },
  },
  {
    part: Ware,
    use: "A thing on the shelves of a store or a list, with its picture and a few facts.",
    states: {
      plain: ware("A name", false),
      picked: ware("Picked", true),
      "out of reach": ware("Too dear", false, true),
    },
  },
  {
    part: Shelves,
    wide: true,
    use: "Eighteen places for wares, with tabs, pages and the picked one at the side.",
    states: {
      "one ware": (
        <Shelves
          tabs={<TabsSample />}
          wares={[ware("A name", true)]}
          page={0}
          onPage={nothing}
          name="A name"
          head={<h2>A name</h2>}
        >
          <p>What it does.</p>
        </Shelves>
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
