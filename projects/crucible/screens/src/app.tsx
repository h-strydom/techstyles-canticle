import { type ReactNode, useCallback, useState } from "react";
import { Button, Dialog, Frame, type MenuEntry } from "interface";
import { ArtNotice } from "./art-notice.tsx";
import type { Door } from "./door.ts";
import { SavesPage } from "./home/saves.tsx";
import { useHome } from "./home/use-home.ts";
import { MatchDialog } from "./melee/match.tsx";
import { Side } from "./melee/side.tsx";
import { Table } from "./melee/table.tsx";
import { type Melee, useMelee } from "./melee/use-melee.ts";
import "./melee/melee.css";

const current = (): void => undefined;

function menu(runs: number): MenuEntry[] {
  const count = runs > 0 ? { count: { number: runs, of: "runs waiting" } } : {};
  return [
    { label: "Grand Melee", current: true, onOpen: current },
    { label: "The Crucible", unavailable: "Not built yet. Runs that you open are kept.", ...count },
    { label: "My Civilisations", unavailable: "Not built yet: mixing comes first." },
    { label: "Items", unavailable: "Not built yet: there are no items." },
    { label: "Store", unavailable: "Not built yet." },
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
  return (
    <Frame
      title="Crucible"
      note="for Age of Empires II"
      entries={menu(screen?.wins.runs ?? 0)}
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
  const [{ visit, table }, setAt] = useState({ visit: 0, table: false });
  const enter = useCallback(() => setAt((before) => ({ visit: before.visit + 1, table: true })), []);
  const saves = useHome(door, enter);
  if (!table) {
    return <SavesPage saves={saves} />;
  }
  const leave = (): void => {
    saves.refresh();
    setAt({ visit, table: false });
  };
  return <Playing key={visit} door={door} leave={leave} />;
}
