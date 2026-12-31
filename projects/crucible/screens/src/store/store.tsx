import { type ReactNode, useEffect, useState } from "react";
import { Frame, type MenuEntry } from "interface";
import { ArtNotice } from "../art-notice.tsx";
import type { Door } from "../door.ts";
import type { Entry } from "../values.ts";
import { Civilisations } from "./civilisations.tsx";
import { CrownShopPage } from "./crowns.tsx";
import { GloryStore } from "./glory.tsx";

type Page = "civilisations" | "glory" | "crown_shop";

const PAGES: { page: Page; label: string }[] = [
  { page: "civilisations", label: "Civilisations" },
  { page: "glory", label: "Glory Store" },
  { page: "crown_shop", label: "Crown Shop" },
];

const SHOWN = { civilisations: Civilisations, glory: GloryStore, crown_shop: CrownShopPage };

/** The Store of the open save, with a menu of its own. It has the pages that there is something to buy on. */
export function Store({
  door,
  entries,
  opened,
  back,
}: {
  door: Door;
  entries: readonly Entry[];
  opened: (...entries: string[]) => void;
  back: () => void;
}): ReactNode {
  const there = PAGES.filter(({ page }) => entries.some((each) => each.id === page));
  const [page, setPage] = useState<Page>(there[0]?.page ?? "civilisations");
  // What is shown is opened, the Store with it.
  const unseen = entries.some((each) => each.new && (each.id === "store" || each.id === page));
  useEffect(() => {
    if (unseen) {
      opened("store", page);
    }
  }, [unseen, page, opened]);
  const Shown = SHOWN[page];
  const menu = there.map((each): MenuEntry => {
    const fresh = entries.some((entry) => entry.id === each.page && entry.new);
    return { label: each.label, fresh, current: page === each.page, onOpen: () => setPage(each.page) };
  });
  return (
    <Frame
      title="Store"
      note="Spend what your battles earned"
      entries={menu}
      last={{ label: "Back", onOpen: back }}
      foot={<ArtNotice />}
    >
      <Shown door={door} />
    </Frame>
  );
}
