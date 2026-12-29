/* What the Grand Melee holds while it is open: the table, and the battle that is out. */
import { useCallback, useEffect, useRef, useState } from "react";
import type { Door } from "../door.ts";
import type { Match, Pretended, Screen } from "../values.ts";

/* Below this nobody needs to be told to wait. */
const SLOW = 500;
const AGAIN = 1000;

export interface Melee {
  screen: Screen | null;
  /** The answer takes longer than half a second. */
  slow: boolean;
  /** The battle whose dialog is open, or none. */
  match: Match | null;
  told: string;
  dismiss: () => void;
  roll: () => void;
  back: () => void;
  difficulty: (at: number) => void;
  play: () => void;
  pretend: (outcome: Pretended) => void;
  close: () => void;
}

function isOut(match: Match | null): boolean {
  return match?.state === "waiting" || match?.state === "playing";
}

function isPaid(match: Match | null): boolean {
  return match?.state === "won" || match?.state === "lost";
}

type Run = <T>(asked: Promise<T>, take: (answer: T) => void) => void;

/* Runs a call, says when it is slow, and tells the player when it fails. */
function useCalls(tell: (text: string) => void): [boolean, Run] {
  const [slow, setSlow] = useState(false);
  const open = useRef(0);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  const run = useCallback<Run>(
    (asked, take) => {
      open.current += 1;
      clearTimeout(timer.current);
      timer.current = setTimeout(() => setSlow(true), SLOW);
      asked
        .then(take, (error: unknown) => tell(error instanceof Error ? error.message : String(error)))
        .finally(() => {
          open.current -= 1;
          if (open.current === 0) {
            clearTimeout(timer.current);
            setSlow(false);
          }
        });
    },
    [tell],
  );
  return [slow, run];
}

/* Asks every second while a battle is out, also with its dialog closed, so that no result is missed. */
function useWatch(door: Door, out: Match | null, sample: boolean, arrived: (match: Match) => void): void {
  useEffect(() => {
    const ask = (): void => {
      door.match().then(arrived, () => arrived({ ...emptyMatch(out), state: out?.state ?? "waiting" }));
    };
    const timer = isOut(out) && !sample ? setTimeout(ask, AGAIN) : undefined;
    return () => clearTimeout(timer);
  }, [door, out, sample, arrived]);
}

/* A call that failed leaves the battle as it was, and the next one is tried. */
function emptyMatch(out: Match | null): Match {
  return { state: "none", sample: false, title: "", lines: [], paid: [], wins: null, ...out };
}

export function useMelee(door: Door): Melee {
  const [screen, setScreen] = useState<Screen | null>(null);
  const [match, setMatch] = useState<Match | null>(null);
  const [open, setOpen] = useState(false);
  const [told, tell] = useState("");
  const [slow, run] = useCalls(tell);
  const rolling = useRef(false);

  const show = useCallback((next: Screen) => {
    setScreen(next);
    tell(next.notice);
  }, []);
  const arrived = useCallback((next: Match) => {
    setMatch(next);
    if (!isOut(next)) {
      setOpen(true);
    }
  }, []);
  useEffect(() => run(door.screen(), show), [door, run, show]);
  useWatch(door, match, screen?.sample ?? false, arrived);

  const roll = (): void => {
    if (!rolling.current) {
      rolling.current = true;
      run(
        door.roll().finally(() => {
          rolling.current = false;
        }),
        show,
      );
    }
  };
  const shown = (next: Match): void => {
    setMatch(next);
    setOpen(true);
  };
  const close = (): void => {
    setOpen(false);
    // A paid battle is gone from the table: the core rolls the next one.
    if (isPaid(match)) {
      setMatch(null);
      run(door.screen(), show);
    }
  };

  return {
    screen,
    slow,
    match: open ? match : null,
    told,
    dismiss: () => tell(""),
    roll,
    back: () => run(door.back(), show),
    difficulty: (at) => run(door.difficulty(at), show),
    play: () => run(door.play(), shown),
    pretend: (outcome) => run(door.pretend(outcome), shown),
    close,
  };
}
