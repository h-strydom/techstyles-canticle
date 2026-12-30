import { type ReactNode, useCallback, useState } from "react";
import { Button, Dialog, Frame, type MenuEntry } from "interface";
import { ArtNotice } from "./art-notice.tsx";
import { Choose } from "./choose/choose.tsx";
import type { Door } from "./door.ts";
import { HomeFrame } from "./home/home-frame.tsx";
import type { Page } from "./home/menu.ts";
import { SavesPage } from "./home/saves.tsx";
import { useHome } from "./home/use-home.ts";
import { MatchDialog } from "./melee/match.tsx";
import { Side } from "./melee/side.tsx";
import { Table } from "./melee/table.tsx";
import { type Melee, useMelee } from "./melee/use-melee.ts";
import { Store } from "./store/store.tsx";
import "./melee/melee.css";

const current = (): void => undefined;

function menu(runs: number, shop: () => void): MenuEntry[] {
  const count = runs > 0 ? { count: { number: runs, of: "runs waiting" } } : {};
  return [
    { label: "Grand Melee", current: true, onOpen: current },
    { label: "The Crucible", unavailable: "Not built yet. Runs that you open are kept.", ...count },
    { label: "My Civilisations", unavailable: "Not built yet: mixing comes first." },
    { label: "Items", unavailable: "Not built yet: there are no items." },
    { label: "Store", onOpen: shop },
    { label: "History", unavailable: "Not built yet." },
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

/* The open save at the table. */
function Playing({ door, leave }: { door: Door; leave: () => void }): ReactNode {
  const melee = useMelee(door);
  const { screen } = melee;
  const [shopping, setShopping] = useState(false);
  if (shopping) {
    return <Store door={door} back={() => setShopping(false)} />;
  }
  return (
    <Frame
      title="Crucible"
      note="for Age of Empires II"
      entries={menu(screen?.wins.runs ?? 0, () => setShopping(true))}
      last={{ label: "Saves", onOpen: leave }}
      foot={<Foot sample={screen?.sample ?? false} />}
    >
      {screen === null ? (
        <output className="waiting-first">{melee.slow ? "Rolling the first map" : ""}</output>
      ) : (
        <div className="melee">
          <Table screen={screen} slow={melee.slow} />
          <Side screen={screen} melee={melee} />
        </div>
      )}
      <MatchDialog melee={melee} />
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
