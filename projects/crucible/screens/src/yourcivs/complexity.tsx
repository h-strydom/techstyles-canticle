/* What the pieces of another civilisation take of the room. A piece of your own takes nothing. */
import type { ReactNode } from "react";
import type { YourCivs } from "../values.ts";
import "./complexity.css";

export const spoken = (cost: number): string => (cost === 0 ? "free" : String(cost));

/** The cost at the end of a piece, or why it does not go in. */
export function Cost({ cost, short = "" }: { cost: number; short?: string }): ReactNode {
  if (short !== "") {
    return (
      <span className="yc-cost short">
        {short.split(", ").map((line) => (
          <span key={line}>{line}</span>
        ))}
      </span>
    );
  }
  return <span className={cost === 0 ? "yc-cost free" : "yc-cost"}>{spoken(cost)}</span>;
}

/* In the units of the drawing: the whole bar, its height in the same scale, and the gap after a part. */
const WIDTH = 1000;
const HEIGHT = 55;
const GAP = 7;

/* Slanted stripes, for what is only looked at. */
function Stripes({ id }: { id: string }): ReactNode {
  return (
    <pattern id={id} width="20" height="20" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect className="yc-ground" width="20" height="20" />
      <rect className="yc-stripe" width="10" height="20" />
    </pattern>
  );
}

/** The room as a bar: a part for each borrowed piece, and the part that the piece looked at would add. */
export function Room({ yours, at = "", next = 0 }: { yours: YourCivs; at?: string; next?: number }): ReactNode {
  const { used, room, places } = yours;
  const held = places.find((each) => each.key === at)?.cost ?? 0;
  const adds = at === "" ? 0 : Math.max(next - held, 0);
  const over = used + adds > room;
  const wide = (cost: number): number => (WIDTH * cost) / room;
  const borrowed = places.filter((place) => place.cost > 0);
  const before = (index: number): number => borrowed.slice(0, index).reduce((sum, place) => sum + place.cost, 0);
  return (
    <div className="yc-room">
      <span className="yc-room-said">
        <b>{used}</b> of {room} complexity
      </span>
      <svg
        className="yc-bar"
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        preserveAspectRatio="none"
        role="img"
        aria-label={`Complexity: ${used} of ${room}`}
      >
        <defs>
          <Stripes id="yc-adds" />
          <Stripes id="yc-over" />
        </defs>
        {borrowed.map((place, index) => (
          <rect
            key={place.key}
            className="yc-part"
            x={wide(before(index))}
            width={Math.max(0, wide(place.cost) - GAP)}
            height={HEIGHT}
          >
            <title>{`${place.civ}: ${place.name === "" ? place.text : place.name}: ${place.cost}`}</title>
          </rect>
        ))}
        {adds === 0 ? null : (
          <rect
            className={over ? "yc-adds over" : "yc-adds"}
            x={wide(used)}
            width={wide(Math.max(0, Math.min(adds, room - used)))}
            height={HEIGHT}
          />
        )}
      </svg>
    </div>
  );
}
