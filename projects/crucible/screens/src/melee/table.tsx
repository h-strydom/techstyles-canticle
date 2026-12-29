/* The round table: the map in the middle, and everyone around it. */
import type { ReactNode } from "react";
import { Hint } from "interface";
import { ForEveryone, type GlobalModifier, KindName, MapTile, Modifier, NoModifier, Shield } from "../parts/index.ts";
import type { Modifier as Card, Screen, Seat } from "../values.ts";
import { civArt, goalArt, mapArt } from "./art.ts";

/* Where the others sit, by their number. Place 0 is yours, then clockwise; the ally sits next to you. */
const PLACES: readonly (readonly number[])[] = [
  [],
  [4],
  [3, 5],
  [2, 4, 6],
  [2, 3, 5, 6],
  [1, 3, 4, 5, 7],
  [1, 2, 3, 5, 6, 7],
  [1, 2, 3, 4, 5, 6, 7],
];
/* A seat has room for two modifiers. Of more, one is shown and the others are counted. */
const ROOM = 2;

function forEveryone({ name, text, much, lowers }: Card): GlobalModifier {
  const known = { kind: "global", name, text } as const;
  if (much === "") {
    return known;
  }
  return lowers ? { ...known, lowers: much } : { ...known, raises: much };
}

function Curse({ curse, on }: { curse: Card; on: string }): ReactNode {
  const raises = curse.much === "" ? {} : { raises: curse.much };
  return <Modifier kind="curse" name={curse.name} text={curse.text} on={on} {...raises} />;
}

function Curses({ seat }: { seat: Seat }): ReactNode {
  const all = seat.curses;
  const shown = all.length > ROOM ? all.slice(0, ROOM - 1) : all;
  const rest = all.slice(shown.length);
  const more = `${rest.length} more curses`;
  return (
    <div className="seat-curses">
      <KindName kind="curse" />
      {shown.map((curse) => (
        <Curse key={curse.name} curse={curse} on={seat.civ} />
      ))}
      {rest.length === 0 ? null : (
        <Hint
          tip={{ title: more, lines: rest.map((curse) => `${curse.name}: ${curse.text}`) }}
          label={more}
          className="seat-more"
        >
          {`and ${more}`}
        </Hint>
      )}
    </div>
  );
}

function Under({ seat }: { seat: Seat }): ReactNode {
  if (seat.ally) {
    return (
      <div className="seat-none ally">
        <b>Your ally</b>
      </div>
    );
  }
  return seat.curses.length > 0 ? (
    <Curses seat={seat} />
  ) : (
    <div className="seat-none">
      <NoModifier text="No curse" />
    </div>
  );
}

function Place({ seat, at }: { seat: Seat; at: number }): ReactNode {
  return (
    <div className={`seat seat-${at}`}>
      <Shield civilisation={seat.civ} art={civArt(seat.art)} size="large" />
      <b className="seat-name">{seat.civ}</b>
      <Under seat={seat} />
    </div>
  );
}

function You({ screen }: { screen: Screen }): ReactNode {
  const boons = screen.board?.boons ?? [];
  return (
    <div className="you">
      <div className="you-name">
        <Shield civilisation={screen.own.name} art={civArt(screen.own.art)} size="large" />
        <b>You</b>
        <span>{screen.own.name}</span>
      </div>
      <div className="you-boons">
        <KindName kind="boon" />
        {boons.length === 0 ? <NoModifier text="No boon this time" /> : null}
        {boons.map(({ name, text, much }) => (
          <Modifier key={name} kind="boon" name={name} text={text} {...(much === "" ? {} : { lowers: much })} />
        ))}
      </div>
    </div>
  );
}

function Round({ screen }: { screen: Screen }): ReactNode {
  const { board } = screen;
  if (board === null) {
    return (
      <div className="round">
        <p className="round-empty">{screen.empty}</p>
      </div>
    );
  }
  const places = PLACES[board.seats.length] ?? [];
  const art = mapArt(board.map_art);
  const sign = goalArt(board.goal.art);
  return (
    <div className="round">
      <div className="round-map">
        <MapTile
          name={board.map}
          art={art}
          dials={board.dials}
          {...(sign === undefined ? {} : { goal: { ...board.goal, art: sign } })}
        />
      </div>
      {board.seats.map((seat, index) => (
        <Place key={seat.civ} seat={seat} at={places[index] ?? 0} />
      ))}
      <You screen={screen} />
    </div>
  );
}

export function Table({ screen, slow }: { screen: Screen; slow: boolean }): ReactNode {
  return (
    <div className="melee-table">
      <div className="melee-head">
        <h2>Grand Melee</h2>
        <ForEveryone modifiers={screen.board?.globals.map(forEveryone) ?? []} />
      </div>
      <Round screen={screen} />
      <output className="melee-busy">{slow ? "Rolling the next map" : ""}</output>
    </div>
  );
}
