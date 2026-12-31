/* The Lost Art is a tile of its own: one technology that the civilisation goes without. */
import { Button, Choice, Dialog } from "interface";
import { type ReactNode, useState } from "react";
import { Emblem } from "../parts/index.ts";
import type { YourCivs } from "../values.ts";
import type { Civs } from "./use-civs.ts";

export function LostArt({ found, civs }: { found: YourCivs["lost_art"]; civs: Civs }): ReactNode {
  const [open, setOpen] = useState(false);
  const off = found.why !== "";
  const take = (name: string): void => {
    civs.lostArt(name);
    setOpen(false);
  };
  return (
    <div className="yc-u">
      <small>Lost Art</small>
      <Choice
        look={found.picked === "" ? "yc-tile tech empty" : "yc-tile tech swapped"}
        off={off}
        tip={off ? { title: "Lost Art", lines: [found.why] } : undefined}
        onPick={() => setOpen(true)}
      >
        <span className="yc-tile-art">
          <Emblem name={found.picked || "Art"} />
        </span>
        <span className="yc-tile-name">{found.picked || "Pick one"}</span>
      </Choice>
      <span className="yc-pips" />
      {off ? <span className="yc-shut">{found.why}</span> : null}
      {open ? (
        <Dialog
          title="Lost Art"
          onClose={() => setOpen(false)}
          actions={<Button label="Close" onPress={() => setOpen(false)} />}
        >
          <div className="yc-arts">
            {found.choices.map((name) => (
              <Button key={name} label={name} look="quiet" onPress={() => take(name)} />
            ))}
            {found.picked === "" ? null : <Button label="Give it back" look="quiet" onPress={() => take("")} />}
          </div>
        </Dialog>
      ) : null}
    </div>
  );
}
