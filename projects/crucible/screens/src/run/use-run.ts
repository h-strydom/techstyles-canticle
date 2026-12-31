/* What the page of a run holds while it is open: the page, and the battle that is out. */
import { useCallback, useEffect, useState } from "react";
import type { RunDoor } from "../door.ts";
import type { Match, Pretended, RunPage } from "../values.ts";

const AGAIN = 1000;

export interface Run {
  page: RunPage | null;
  /** The battle whose dialog is open, or none. */
  match: Match | null;
  told: string;
  dismiss: () => void;
  difficulty: (at: number) => void;
  pick: (place: number) => void;
  claim: (place: number) => void;
  play: () => void;
  pretend: (outcome: Pretended) => void;
  drop: () => void;
  takeLoss: () => void;
  close: () => void;
}

export function isPaid(match: Match): boolean {
  return match.state === "won" || match.state === "lost";
}

export function useRun(door: RunDoor): Run {
  const [page, setPage] = useState<RunPage | null>(null);
  const [match, setMatch] = useState<Match | null>(null);
  const [told, tell] = useState("");
  const fail = useCallback((error: unknown) => tell(error instanceof Error ? error.message : String(error)), []);
  const show = useCallback((asked: Promise<RunPage>) => void asked.then(setPage, fail), [fail]);
  const heard = useCallback(
    (asked: Promise<Match>) => void asked.then((next) => setMatch(next.state === "none" ? null : next), fail),
    [fail],
  );

  useEffect(() => {
    show(door.page());
    heard(door.match());
  }, [door, show, heard]);

  // A battle that is out is asked about until it has a result. With sample data the player gives it.
  useEffect(() => {
    if (match === null || !match.watch || match.sample || isPaid(match)) {
      return () => undefined;
    }
    const timer = setTimeout(() => heard(door.match()), AGAIN);
    return () => clearTimeout(timer);
  }, [door, match, heard]);

  return {
    page,
    match,
    told,
    dismiss: () => tell(""),
    difficulty: (at) => show(door.difficulty(at)),
    pick: (place) => show(door.pick(page?.stage ?? 0, place)),
    claim: (place) => show(door.claim(place)),
    play: () => {
      heard(door.play());
      show(door.page()); // a battle may have been rolled anew
    },
    pretend: (outcome) => heard(door.pretend(outcome)),
    drop: () => heard(door.drop()),
    takeLoss: () => heard(door.takeLoss()),
    close: () => {
      // A paid battle is done with: the core lets go of it, and the page shows what follows.
      if (match !== null && isPaid(match)) {
        setMatch(null);
        void door.seen().then(() => show(door.page()), fail);
        return;
      }
      setMatch(null);
      show(door.page());
    },
  };
}
