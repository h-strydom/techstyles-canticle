/* The places around the table, and the map between them. */
import type { ReactNode } from "react";
import { Hint } from "interface";
import { CornerSign, EmptyPlace, MapPicture, Modifier, PlaceCard, Strip } from "../parts/index.ts";
import type { Modifier as Card, Screen, Seat } from "../values.ts";
import { civArt, mapArt, signArt } from "./art.ts";

/* The places row by row, left then right. Yours is the lowest on the left, and your ally sits above you. */
const PLACES = [0, 1, 2, 3, 4, 5, 6, 7] as const;
const YOURS = 6;
const ALLY = 4;
/* In this order the enemies take the places, from the top. */
const ENEMIES = [0, 1, 2, 3, ALLY, 5, 7] as const;
/* A place has room for three modifiers. Of more, two are shown and the others are counted. */
const ROOM = 3;
const CORNERS = ["top-left", "top-right", "bottom-left", "bottom-right"] as const;

function Chip({ card, on }: { card: Card; on: string }): ReactNode {
  const { name, text, much } = card;
  return <Modifier kind="curse" name={name} text={text} on={on} {...(much === "" ? {} : { raises: much })} />;
}

function Boon({ card }: { card: Card }): ReactNode {
  const { name, text, much } = card;
  return <Modifier kind="boon" name={name} text={text} {...(much === "" ? {} : { lowers: much })} />;
}

function Global({ card }: { card: Card }): ReactNode {
  const { name, text, much, lowers } = card;
  const moves = much === "" ? {} : lowers ? { lowers: much } : { raises: much };
  return <Modifier kind="global" name={name} text={text} {...moves} />;
}

function Curses({ seat }: { seat: Seat }): ReactNode {
  const all = seat.curses;
  if (all.length === 0) {
    return <p className="quiet-words">No curse</p>;
  }
  const shown = all.length > ROOM ? all.slice(0, ROOM - 1) : all;
  const rest = all.slice(shown.length);
  const more = `${rest.length} more curses`;
  return (
    <>
      {shown.map((curse) => (
        <Chip key={curse.name} card={curse} on={seat.civ} />
      ))}
      {rest.length === 0 ? null : (
        <Hint
          tip={{ title: more, lines: rest.map((curse) => `${curse.name}: ${curse.text}`) }}
          label={more}
          className="place-more"
        >
          {`and ${more}`}
        </Hint>
      )}
    </>
  );
}

function Enemy({ seat }: { seat: Seat }): ReactNode {
  return (
    <PlaceCard name={seat.civ} note={seat.ally ? "Your ally" : "Enemy"} art={civArt(seat.art)}>
      {seat.ally ? null : <Curses seat={seat} />}
    </PlaceCard>
  );
}

function You({ screen }: { screen: Screen }): ReactNode {
  const boons = screen.board?.boons ?? [];
  return (
    <PlaceCard name={screen.own.name} note="You" art={civArt(screen.own.art)} mine={true}>
      {boons.length === 0 ? <p className="quiet-words">No boon</p> : null}
      {boons.map((boon) => (
        <Boon key={boon.name} card={boon} />
      ))}
    </PlaceCard>
  );
}

/* Who sits where. The ally is named first by the core, and keeps the place next to you. */
function seated(seats: readonly Seat[]): Map<number, Seat> {
  const ally = seats.find((seat) => seat.ally);
  const places = ENEMIES.filter((place) => ally === undefined || place !== ALLY);
  const taken = new Map(seats.filter((seat) => !seat.ally).map((seat, index) => [places[index] ?? 0, seat]));
  return ally === undefined ? taken : taken.set(ALLY, ally);
}

export function Places({ screen }: { screen: Screen }): ReactNode {
  const taken = seated(screen.board?.seats ?? []);
  return PLACES.map((place) => {
    const seat = taken.get(place);
    return (
      <div key={place} className={`seat seat-${place}`}>
        {place === YOURS ? <You screen={screen} /> : null}
        {place !== YOURS && seat !== undefined ? <Enemy seat={seat} /> : null}
        {place !== YOURS && seat === undefined ? <EmptyPlace /> : null}
      </div>
    );
  });
}

export function MapCard({ screen }: { screen: Screen }): ReactNode {
  const { board } = screen;
  if (board === null) {
    return (
      <section className="melee-map" aria-label="The map">
        <p className="map-empty">{screen.empty}</p>
      </section>
    );
  }
  return (
    <section className="melee-map" aria-label="The map">
      <h2 title={board.map}>{board.map}</h2>
      <div className="map-round">
        <MapPicture name={board.map} art={mapArt(board.map_art)} />
        {board.corners.map((corner, index) => (
          <CornerSign
            key={corner.title}
            title={corner.title}
            name={corner.name}
            more={corner.more}
            lines={corner.lines}
            art={signArt(corner.art)}
            at={CORNERS[index] ?? "top-left"}
          />
        ))}
      </div>
      <div className="map-everyone">
        <h3>For everyone</h3>
        <Strip label="For everyone">
          {board.globals.map((card) => (
            <li key={card.name}>
              <Global card={card} />
            </li>
          ))}
          {board.globals.length === 0 ? <li className="quiet-words">Nothing this time</li> : null}
        </Strip>
      </div>
    </section>
  );
}
