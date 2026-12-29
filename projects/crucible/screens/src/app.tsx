import type { ReactNode } from "react";
import { Button, Dialog, Frame, Hint, type MenuEntry } from "interface";
import type { Door } from "./door.ts";
import { MatchDialog } from "./melee/match.tsx";
import { Side } from "./melee/side.tsx";
import { Table } from "./melee/table.tsx";
import { type Melee, useMelee } from "./melee/use-melee.ts";
import "./melee/melee.css";

/* BOR-6: an app that shows art of the game carries Microsoft's notice. */
const NOTICE = [
  "Age of Empires II: Definitive Edition © Microsoft Corporation.",
  "Crucible was created under Microsoft's Game Content Usage Rules using assets from Age of Empires II: Definitive Edition, and it is not endorsed by or affiliated with Microsoft.",
  "https://www.xbox.com/en-US/developers/rules",
];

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
      <Hint tip={{ title: "Art of the game", lines: NOTICE }} label="Art of the game" className="art-notice">
        Art © Microsoft
      </Hint>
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

export function App({ door }: { door: Door }): ReactNode {
  const melee = useMelee(door);
  const { screen } = melee;
  return (
    <Frame
      title="Crucible"
      note="for Age of Empires II"
      entries={menu(screen?.wins.runs ?? 0)}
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
