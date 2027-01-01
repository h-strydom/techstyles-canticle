/* What the page of a run holds while it is open: the page, and the battle that is out. */
import { useCallback, useEffect, useRef, useState } from "react";
import type { RunDoor } from "../door.ts";
import { isPaid, useBattle } from "../melee/use-battle.ts";
import type { Match, Pretended, RunPage } from "../values.ts";

export interface Run {
  page: RunPage | null;
  /** A battle is being written into the game. */
  writing: boolean;
  /** A pick of a boon is under way. */
  picking: boolean;
  /** The battle whose dialog is open, or none. */
  match: Match | null;
  told: string;
  dismiss: () => void;
  difficulty: (at: number) => void;
  pick: (place: number) => void;
  crown: (action: string, choice: string) => void;
  claim: (place: number) => void;
  play: () => void;
  pretend: (outcome: Pretended) => void;
  drop: () => void;
  again: () => void;
  takeLoss: () => void;
  close: () => void;
}

/** `paid` is called after something was paid, which the menu may have to show. */
export function useRun(door: RunDoor, paid: () => void): Run {
  const [page, setPage] = useState<RunPage | null>(null);
  const [told, tell] = useState("");
  const fail = useCallback((error: unknown) => tell(error instanceof Error ? error.message : String(error)), []);
  const show = useCallback((asked: Promise<RunPage>) => void asked.then(setPage, fail), [fail]);
  // As in the Grand Melee: a battle that is out is asked about, whatever is closed or fails meanwhile.
  const { shown: match, answer, close: shut } = useBattle(door, page?.sample ?? false);
  const heard = (asked: Promise<Match>): void => void asked.then(answer, fail);
  const busy = useRef(false);
  const [writing, setWriting] = useState(false);
  // Writing takes seconds, and a second press would write the battle anew while the game loads the first.
  const write = (ask: () => Promise<Match>): void => {
    if (busy.current) {
      return;
    }
    busy.current = true;
    setWriting(true);
    heard(
      ask().finally(() => {
        busy.current = false;
        setWriting(false);
      }),
    );
    show(door.page()); // a battle may have been rolled anew
  };

  const taking = useRef(false);
  const [picking, setPicking] = useState(false);
  // The offer stays on the screen until the answer is there, and a second click must not reach the next one.
  const pick = (place: number): void => {
    if (taking.current || page === null) {
      return;
    }
    taking.current = true;
    setPicking(true);
    show(
      door.pick(page.offer_number, place).finally(() => {
        taking.current = false;
        setPicking(false);
      }),
    );
  };

  useEffect(() => {
    show(door.page());
  }, [door, show]);

  return {
    page,
    writing,
    picking,
    match,
    told,
    dismiss: () => tell(""),
    difficulty: (at) => show(door.difficulty(at)),
    pick,
    claim: (place) => show(door.claim(place).finally(paid)),
    crown: (action, choice) => show(door.crown(action, choice)),
    play: () => write(door.play),
    pretend: (outcome) => heard(door.pretend(outcome)),
    drop: () => heard(door.drop()),
    again: () => write(door.again),
    takeLoss: () => heard(door.takeLoss()),
    close: () => {
      shut();
      // A paid battle is done with: the core lets go of it, and the page shows what follows.
      if (isPaid(match)) {
        void door.seen().then(() => {
          show(door.page());
          paid();
        }, fail);
        return;
      }
      show(door.page());
    },
  };
}
