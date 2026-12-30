import type { ReactNode } from "react";
import { Frame } from "interface";
import { ArtNotice } from "../art-notice.tsx";
import { homeMenu, type Page } from "./menu.ts";
import type { Saves } from "./use-home.ts";

/** What stands around each page before a game is open: the menu with Exit, and whose art it is. */
export function HomeFrame({
  saves,
  page,
  go,
  children,
}: {
  saves: Saves;
  page: Page;
  go: (page: Page) => void;
  children: ReactNode;
}): ReactNode {
  return (
    <Frame
      title="Crucible"
      note="for Age of Empires II"
      entries={homeMenu(saves, page, go)}
      last={{ label: "Exit", onOpen: saves.exit }}
      foot={
        <>
          {saves.home?.sample === true ? <p>Sample data: nothing here was seen in the game.</p> : null}
          <ArtNotice />
        </>
      }
    >
      {children}
    </Frame>
  );
}
