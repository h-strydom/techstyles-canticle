/* What Your Civs holds while it is open: your civilisation, and the pieces that could go into the open place. */
import { useEffect, useMemo, useState } from "react";
import type { Door } from "../door.ts";
import type { Option, YourCivs } from "../values.ts";

export interface Civs {
  /** The pieces for a place, or none while they are on their way. */
  options: (place: string) => readonly Option[] | null;
  choose: (civ: string) => void;
  swap: (place: string, key: string) => Promise<boolean>;
  twice: (place: string) => void;
  lostArt: (name: string) => void;
  setAge: (place: string, age: string) => void;
  setVersion: (place: string, version: string) => void;
  improve: (place: string) => void;
}

export interface Held {
  yours: YourCivs | null;
  civs: Civs;
  told: string;
  dismiss: () => void;
}

type Found = { place: string; of: YourCivs; options: readonly Option[] };

function words(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

export function useCivs(door: Door, open: string): Held {
  const [yours, setYours] = useState<YourCivs | null>(null);
  const [told, tell] = useState("");
  const [found, setFound] = useState<Found | null>(null);
  const actions = useMemo(() => {
    const act = (asked: Promise<YourCivs>): Promise<boolean> =>
      asked.then(
        (next) => {
          setYours(next);
          tell(next.notice);
          return true;
        },
        (error: unknown) => {
          tell(words(error));
          return false;
        },
      );
    return {
      load: () => act(door.yourCivs()),
      choose: (civ: string) => void act(door.chooseCiv(civ)),
      swap: (place: string, key: string) => act(door.swap(place, key)),
      twice: (place: string) => void act(door.twice(place)),
      lostArt: (name: string) => void act(door.lostArt(name)),
      setAge: (place: string, age: string) => void act(door.setAge(place, age)),
      setVersion: (place: string, version: string) => void act(door.setVersion(place, version)),
      improve: (place: string) => void act(door.improve(place)),
    };
  }, [door]);
  useEffect(() => void actions.load(), [actions]);
  // What can go in changes with every change of the civilisation, so it is asked for again.
  useEffect(() => {
    if (open !== "" && yours !== null) {
      door.options(open).then(
        (options) => setFound({ place: open, of: yours, options }),
        (error: unknown) => tell(words(error)),
      );
    }
  }, [door, open, yours]);
  const options = (place: string): readonly Option[] | null => (found?.place === place ? found.options : null);
  return { yours, civs: { ...actions, options }, told, dismiss: () => tell("") };
}
