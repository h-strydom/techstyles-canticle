import { type ReactNode, useState } from "react";
import { Frame, type MenuEntry } from "interface";
import { ArtNotice } from "../art-notice.tsx";
import type { Door } from "../door.ts";
import { Civilisations } from "./civilisations.tsx";
import { GloryStore } from "./glory.tsx";

type Page = "civs" | "glory";

function menu(page: Page, open: (page: Page) => void): MenuEntry[] {
  return [
    { label: "Civilisations", current: page === "civs", onOpen: () => open("civs") },
    { label: "Glory Store", current: page === "glory", onOpen: () => open("glory") },
    { label: "Crown Shop", unavailable: "Not built yet." },
  ];
}

/** The Store of the open save, with a menu of its own. */
export function Store({ door, back }: { door: Door; back: () => void }): ReactNode {
  const [page, setPage] = useState<Page>("civs");
  return (
    <Frame
      title="Store"
      note="Spend what your battles earned"
      entries={menu(page, setPage)}
      last={{ label: "Back", onOpen: back }}
      foot={<ArtNotice />}
    >
      {page === "civs" ? <Civilisations door={door} /> : <GloryStore door={door} />}
    </Frame>
  );
}
