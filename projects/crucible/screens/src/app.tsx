import { type ReactNode, useState } from "react";
import { Button, Dialog, Frame, Hint, type MenuEntry } from "interface";
import type { Door } from "./door.ts";
import { MatchDialog } from "./melee/match.tsx";
import { Side } from "./melee/side.tsx";
import { Table } from "./melee/table.tsx";
import { type Melee, useMelee } from "./melee/use-melee.ts";
import { YourCivsScreen } from "./yourcivs/your-civs.tsx";
import "./melee/melee.css";

/* BOR-6: an app that shows art of the game carries Microsoft's notice. */
const NOTICE = [
  "Age of Empires II: Definitive Edition © Microsoft Corporation.",
  "Crucible was created under Microsoft's Game Content Usage Rules using assets from Age of Empires II: Definitive Edition, and it is not endorsed by or affiliated with Microsoft.",
  "https://www.xbox.com/en-US/developers/rules",
];

type Page = "melee" | "civs";

function menu(runs: number, page: Page, open: (page: Page) => void): MenuEntry[] {
  const count = runs > 0 ? { count: { number: runs, of: "runs waiting" } } : {};
  return [
    { label: "Grand Melee", current: page === "melee", onOpen: () => open("melee") },
    { label: "The Crucible", unavailable: "Not built yet. Runs that you open are kept.", ...count },
    { label: "Your Civs", current: page === "civs", onOpen: () => open("civs") },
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

function Grand({ melee }: { melee: Melee }): ReactNode {
  const { screen } = melee;
  if (screen === null) {
    return <output className="waiting-first">{melee.slow ? "Rolling the first map" : ""}</output>;
  }
  return (
    <div className="melee">
      <Table screen={screen} slow={melee.slow} />
      <Side screen={screen} melee={melee} />
    </div>
  );
}

export function App({ door }: { door: Door }): ReactNode {
  const melee = useMelee(door);
  const { screen } = melee;
  const [page, setPage] = useState<Page>("melee");
  const open = (next: Page): void => {
    if (next === "melee" && page !== next) {
      melee.refresh();
    }
    setPage(next);
  };
  return (
    <Frame
      title="Crucible"
      note="for Age of Empires II"
      entries={menu(screen?.wins.runs ?? 0, page, open)}
      foot={<Foot sample={screen?.sample ?? false} />}
    >
      {page === "melee" ? <Grand melee={melee} /> : <YourCivsScreen door={door} />}
      <MatchDialog melee={melee} />
      <Told melee={melee} />
    </Frame>
  );
}
