/* Your Civs: the civilisations that you own, each changed in place. A civilisation's pieces: its uniques as tiles,
   then its bonuses and team bonus. A click on one opens it, to swap or improve. */
import { Badge, Button, Choice, Dialog } from "interface";
import { type ReactNode, useCallback, useState } from "react";
import type { Door } from "../door.ts";
import { civArt, techArt } from "../melee/art.ts";
import { Emblem } from "../parts/index.ts";
import type { Place, YourCivs } from "../values.ts";
import { Cost, Room } from "./complexity.tsx";
import { CivPick } from "./civ-pick.tsx";
import { LostArt } from "./lost-art.tsx";
import { Picker } from "./picker.tsx";
import { Pips, Purse, Tag } from "./parts.tsx";
import { type Civs, type Held, useCivs } from "./use-civs.ts";
import "./your-civs.css";
import "./civ-grid.css";

const SHUT = "Not open yet";

function From({ place }: { place: Place }): ReactNode {
  const art = civArt(place.art);
  return place.swapped ? (
    <span className="yc-from">
      <span className="yc-from-art">
        <Emblem name={place.civ} art={art} />
      </span>
      from {place.civ}
    </span>
  ) : null;
}

/* The mark of a place that can be swapped, or the word that it cannot be yet. */
function SwapMark({ place, corner = false }: { place: Place; corner?: boolean }): ReactNode {
  if (place.shut) {
    return <span className="yc-shut">{SHUT}</span>;
  }
  return place.fixed ? null : <Badge sign="swap" {...(corner ? { corner: "top" } : {})} />;
}

/* A place beside the own ones that nothing stands in yet has no cost to show. */
const empty = (place: Place): boolean => place.added && !place.swapped;

function classes(place: Place, ...more: string[]): string {
  return [...more, place.swapped ? "swapped" : "", place.fixed || place.shut ? "fixed" : ""].join(" ").trim();
}

function Tile({ place, onOpen }: { place: Place; onOpen: () => void }): ReactNode {
  return (
    <div className="yc-u">
      <small>{place.label}</small>
      <Choice
        look={classes(place, "yc-tile", place.kind === "uu" ? "unit" : "tech")}
        tip={{ title: place.name, lines: [place.text] }}
        onPick={onOpen}
      >
        <span className="yc-tile-art">
          <Emblem name={place.name || place.label} art={techArt(place.picture)} />
        </span>
        <span className="yc-tile-name">{place.name || place.text}</span>
        {place.shut ? null : <SwapMark place={place} corner />}
      </Choice>
      <Pips tiers={place.tiers} level={place.level} />
      {place.shut || empty(place) ? null : <Cost cost={place.cost} />}
      <From place={place} />
      {place.shut ? <span className="yc-shut">{SHUT}</span> : null}
    </div>
  );
}

function Row({ place, onOpen }: { place: Place; onOpen: () => void }): ReactNode {
  return (
    <Choice look={classes(place, "yc-row")} onPick={onOpen}>
      <Tag kind={place.tag} name={place.tag_name} />
      <span className="yc-txt">{place.text}</span>
      <From place={place} />
      <Pips tiers={place.tiers} level={place.level} />
      {empty(place) ? <span /> : <Cost cost={place.cost} />}
      <span className="yc-mark">
        <SwapMark place={place} />
      </span>
    </Choice>
  );
}

function CivBox({ yours, onOpen }: { yours: YourCivs; onOpen: () => void }): ReactNode {
  return (
    <Choice
      look="yc-civbox"
      tip={{ title: "Choose a civ", lines: yours.changes }}
      label={`Your main civ: ${yours.civ}. Choose a civ`}
      onPick={onOpen}
    >
      <span className="yc-civbox-art">
        <Emblem name={yours.civ} art={civArt(yours.art)} />
      </span>
      <span>
        <small>Your main civ</small>
        <b>{yours.civ}</b>
      </span>
    </Choice>
  );
}

function Overview({
  yours,
  civs,
  onPlace,
  onCivs,
}: {
  yours: YourCivs;
  civs: Civs;
  onPlace: (key: string) => void;
  onCivs: () => void;
}): ReactNode {
  const of = (...kinds: Place["kind"][]): Place[] => yours.places.filter((each) => kinds.includes(each.kind));
  const rows = (kind: Place["kind"]): ReactNode => (
    <div className="yc-rows">
      {of(kind).map((each) => (
        <Row key={each.key} place={each} onOpen={() => onPlace(each.key)} />
      ))}
    </div>
  );
  return (
    <div className="yc">
      <div className="yc-head">
        <CivBox yours={yours} onOpen={onCivs} />
        <Room yours={yours} />
        <Purse yours={yours} />
      </div>
      <h3 className="yc-sec">Uniques</h3>
      <div className="yc-uniq">
        {of("uu", "ut").map((each) => (
          <Tile key={each.key} place={each} onOpen={() => onPlace(each.key)} />
        ))}
        <LostArt found={yours.lost_art} civs={civs} />
      </div>
      <h3 className="yc-sec">Civ bonuses</h3>
      {rows("bonus")}
      <h3 className="yc-sec">Team bonus</h3>
      {of("team").length === 0 ? <p className="yc-none">Not in our data yet.</p> : rows("team")}
    </div>
  );
}

function Told({ held }: { held: Held }): ReactNode {
  if (held.told === "") {
    return null;
  }
  return (
    <Dialog title="Please note" onClose={held.dismiss} actions={<Button label="Close" onPress={held.dismiss} />}>
      <p>{held.told}</p>
    </Dialog>
  );
}

export function YourCivsScreen({ door }: { door: Door }): ReactNode {
  const [open, setOpen] = useState("");
  const [picking, setPicking] = useState(false);
  const held = useCivs(door, open);
  const { yours, civs } = held;
  const back = useCallback(() => setOpen(""), []);
  if (yours === null) {
    return <Told held={held} />;
  }
  const place = yours.places.find((each) => each.key === open);
  let shown = <Overview yours={yours} civs={held.civs} onPlace={setOpen} onCivs={() => setPicking(true)} />;
  if (place !== undefined) {
    shown = <Picker key={place.key} place={place} yours={yours} civs={civs} onBack={back} />;
  } else if (picking) {
    const pick = (civ: string): void => {
      civs.choose(civ);
      setPicking(false);
    };
    shown = <CivPick yours={yours} onPick={pick} onBack={() => setPicking(false)} />;
  }
  return (
    <>
      {shown}
      <Told held={held} />
    </>
  );
}
