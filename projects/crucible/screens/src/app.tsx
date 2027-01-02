import { type ReactNode, useCallback, useState } from "react";
import { Button, Dialog, Frame, Heading, type MenuEntry } from "interface";
import { ArtNotice } from "./art-notice.tsx";
import { Choose } from "./choose/choose.tsx";
import type { Door } from "./door.ts";
import { Feats } from "./feats/feats.tsx";
import { HomeFrame } from "./home/home-frame.tsx";
import type { Page } from "./home/menu.ts";
import { SavesPage } from "./home/saves.tsx";
import { HistoryPage } from "./history/history.tsx";
import { PlayPick } from "./yourcivs/play-pick.tsx";
import { useHome } from "./home/use-home.ts";
import { Items } from "./items/items.tsx";
import { MatchDialog } from "./melee/match.tsx";
import { Side } from "./melee/side.tsx";
import { MapCard, Places } from "./melee/table.tsx";
import { type Melee, useMelee } from "./melee/use-melee.ts";
import { RunScreen } from "./run/run.tsx";
import { Store } from "./store/store.tsx";
import type { Entry, Screen } from "./values.ts";
import { YourCivsScreen } from "./yourcivs/your-civs.tsx";
import "./melee/melee.css";

/* A page of the open save. */
type Place = "melee" | "play" | "crucible" | "civs" | "store" | "history" | "items" | "feats";

/* The entry of the menu as the save has it: not there, or there with or without its mark, or the count of what waits. */
function extra(entries: readonly Entry[], id: string, entry: MenuEntry): MenuEntry[] {
  const found = entries.find((each) => each.id === id);
  if (found === undefined) {
    return [];
  }
  const count = found.waiting > 0 ? { count: { number: found.waiting, of: "to claim" } } : {};
  return [{ ...entry, fresh: found.new, ...count }];
}

/* The Crucible is in the menu from the time that the first run opened. */
function crucible(wins: Screen["wins"] | undefined, place: Place, open: (place: Place) => void): MenuEntry[] {
  if (wins?.crucible !== true) {
    return [];
  }
  const count =
    wins.runs > 0 ? { count: { number: wins.runs, of: wins.runs === 1 ? "run waiting" : "runs waiting" } } : {};
  return [{ label: "The Crucible", current: place === "crucible", onOpen: () => open("crucible"), ...count }];
}

/* Entries of pages that are not built are not here. The order never changes. */
function menu(screen: Screen | null, place: Place, open: (place: Place) => void): MenuEntry[] {
  const entries = screen?.menu ?? [];
  return [
    { label: "Grand Melee", current: place === "melee" || place === "play", onOpen: () => open("melee") },
    ...crucible(screen?.wins, place, open),
    ...extra(entries, "your_civs", { label: "Your Civs", current: place === "civs", onOpen: () => open("civs") }),
    ...extra(entries, "items", { label: "Items", current: place === "items", onOpen: () => open("items") }),
    ...extra(entries, "store", { label: "Store", onOpen: () => open("store") }),
    ...extra(entries, "feats", { label: "Feats", current: place === "feats", onOpen: () => open("feats") }),
    ...extra(entries, "history", { label: "History", current: place === "history", onOpen: () => open("history") }),
  ];
}

function Foot({ sample }: { sample: boolean }): ReactNode {
  return (
    <>
      {sample ? <p>Sample data: nothing here was seen in the game.</p> : null}
      <ArtNotice />
    </>
  );
}

/* What the player has to be told and close: a fault of the save or of the core. */
function Told({ melee }: { melee: Melee }): ReactNode {
  if (melee.told === "") {
    return null;
  }
  return (
    <Dialog title="Please note" onClose={melee.dismiss} actions={<Button label="Close" onPress={melee.dismiss} />}>
      <p>{melee.told}</p>
    </Dialog>
  );
}

/* Asked once for each new version, while the rules still change often. */
function Recalculate({ melee }: { melee: Melee }): ReactNode {
  if (melee.screen?.recalculate !== true || melee.match !== null) {
    return null;
  }
  const keep = (): void => melee.recalculate("no");
  return (
    <Dialog
      title="Recalculate this save?"
      onClose={keep}
      actions={
        <>
          <Button label="Keep it as it is" look="quiet" onPress={keep} />
          <Button label="Recalculate" onPress={() => melee.recalculate("yes")} />
        </>
      }
    >
      <p>This version is new. You can take back all that you bought, and buy again by the rules of today.</p>
      <p>Feats and achievements wait to be claimed again, with a star on each.</p>
      <p>
        Upgrades, unlocked civilisations and changed pieces go back to the start. Battles, items and Potential stay.
      </p>
    </Dialog>
  );
}

function busyWords({ slow, writing }: Melee): string {
  if (!slow) {
    return "";
  }
  return writing ? "Writing the battle" : "Rolling the next map";
}

/* The table of the Grand Melee. */
function Grand({ melee, onChange }: { melee: Melee; onChange: () => void }): ReactNode {
  const { screen } = melee;
  if (screen === null) {
    return <output className="waiting-first">{melee.slow ? "Rolling the first map" : ""}</output>;
  }
  return (
    <>
      <Heading title="Grand Melee" about="Every enemy that falls pays.">
        <output className="melee-busy">{busyWords(melee)}</output>
      </Heading>
      <div className="melee">
        <Places screen={screen} onChange={onChange} />
        <MapCard screen={screen} />
        <Side screen={screen} melee={melee} />
      </div>
    </>
  );
}

/* The pages that show what the save has kept. */
const KEPT = { history: HistoryPage, feats: Feats, items: Items };

/* The page of the open save beside its menu. */
interface ShownProps {
  place: Place;
  door: Door;
  melee: Melee;
  open: (place: Place) => void;
}

function Shown({ place, door, melee, open }: ShownProps): ReactNode {
  if (place === "history" || place === "items" || place === "feats") {
    // A result that arrives adds a battle, and the page is read anew.
    const Kept = KEPT[place];
    return <Kept key={melee.screen?.fought} door={door} onClaim={melee.refresh} />;
  }
  if (place === "play") {
    return <PlayPick door={door} back={() => open("melee")} />;
  }
  if (place === "crucible") {
    // What is made ready before a run: the items, or the civilisations while no item is owned.
    const ready = melee.screen?.menu.some((each) => each.id === "items") === true ? "items" : "civs";
    return <RunScreen door={door.run} prepare={() => open(ready)} onPaid={melee.refresh} />;
  }
  return place === "civs" ? <YourCivsScreen door={door} /> : <Grand melee={melee} onChange={() => open("play")} />;
}

/* The open save at the table. */
function Playing({ door, leave }: { door: Door; leave: () => void }): ReactNode {
  const melee = useMelee(door);
  const { screen } = melee;
  const [place, setPlace] = useState<Place>("melee");
  // What was done elsewhere, or paid by a run, shows on the table.
  const open = (next: Place): void => {
    if (next === "melee" && place !== next) {
      melee.refresh();
    }
    if (next === "civs" || next === "history" || next === "items" || next === "feats") {
      melee.opened(next === "civs" ? "your_civs" : next);
    }
    setPlace(next);
  };
  if (place === "store") {
    return <Store door={door} entries={screen?.menu ?? []} opened={melee.opened} back={() => open("melee")} />;
  }
  return (
    <Frame
      title="Crucible"
      note="for Age of Empires II"
      entries={menu(screen, place, open)}
      last={{ label: "Saves", onOpen: leave }}
      foot={<Foot sample={screen?.sample ?? false} />}
    >
      <Shown place={place} door={door} melee={melee} open={open} />
      <MatchDialog melee={melee} />
      <Recalculate melee={melee} />
      <Told melee={melee} />
    </Frame>
  );
}

export function App({ door }: { door: Door }): ReactNode {
  // Each visit of the table starts anew, so that nothing of another save stays on it.
  const [{ visit, at }, setAt] = useState<{ visit: number; at: Page | "table" }>({ visit: 0, at: "saves" });
  const enter = useCallback(() => setAt((before) => ({ visit: before.visit + 1, at: "table" })), []);
  const saves = useHome(door, enter);
  const go = (page: Page): void => setAt({ visit, at: page });
  if (at === "table") {
    const leave = (): void => {
      saves.refresh();
      go("saves");
    };
    return <Playing key={visit} door={door} leave={leave} />;
  }
  if (at === "saves") {
    return <SavesPage saves={saves} go={go} />;
  }
  // A save that could not be made is told on the saves page.
  const lock = async (civ: string): Promise<void> => {
    if (!(await saves.newGame(civ))) {
      go("saves");
    }
  };
  return (
    <HomeFrame saves={saves} page={at} go={go}>
      <Choose door={door} onLock={lock} />
    </HomeFrame>
  );
}
