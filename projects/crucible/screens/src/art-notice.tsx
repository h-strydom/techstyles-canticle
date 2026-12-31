import type { ReactNode } from "react";
import { Hint } from "interface";

/* BOR-6: an app that shows art of the game carries Microsoft's notice. The letters are credited beside it. */
const NOTICE = [
  "Age of Empires II: Definitive Edition © Microsoft Corporation.",
  "Crucible was created under Microsoft's Game Content Usage Rules using assets from Age of Empires II: Definitive Edition, and it is not endorsed by or affiliated with Microsoft.",
  "https://www.xbox.com/en-US/developers/rules",
  "Letters: TeX Gyre Pagella, by the GUST e-foundry, under the GUST Font License.",
];

export function ArtNotice(): ReactNode {
  return (
    <Hint tip={{ title: "Art of the game", lines: NOTICE }} label="Art of the game" className="art-notice">
      Art © Microsoft
    </Hint>
  );
}
