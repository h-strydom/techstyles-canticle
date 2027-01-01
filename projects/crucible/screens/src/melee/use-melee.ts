/* What the Grand Melee holds while it is open: the table, and the battle that is out. */
import { useCallback, useEffect, useRef, useState } from "react";
import type { Door } from "../door.ts";
import { isPaid, useBattle } from "./use-battle.ts";
import type { Match, Pretended, Screen } from "../values.ts";

/* Below this nobody needs to be told to wait. */
const SLOW = 500;

export interface Melee {
  screen: Screen | null;
  /** The answer takes longer than half a second. */
  slow: boolean;
  /** A battle is being written into the game. */
  writing: boolean;
  /** The battle whose dialog is open, or none. */
  match: Match | null;
  told: string;
  dismiss: () => void;
  roll: () => void;
  back: () => void;
  difficulty: (at: number) => void;
  levels: (potential: number, chaos: number) => void;
  recalculate: (wanted: "yes" | "no") => void;
  play: () => void;
  pretend: (outcome: Pretended) => void;
  drop: () => void;
  again: () => void;
  takeLoss: () => void;
  close: () => void;
  /** Asks for the table again, after something else changed what it shows. */
  refresh: () => void;
  /** Takes the mark off entries of the menu that were opened. */
  opened: (...entries: string[]) => void;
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

export function useMelee(door: Door): Melee {
  const [screen, setScreen] = useState<Screen | null>(null);
  const [told, tell] = useState("");
  const [slow, run] = useCalls(tell);
  const rolling = useRef(false);
  const busy = useRef(false);
  const [writing, setWriting] = useState(false);
  const noticed = useRef(new Set<string>());
  const { shown, answer, close: shut } = useBattle(door, screen?.sample ?? false);

  const show = useCallback((next: Screen) => {
    setScreen(next);
    if (next.notice !== "" && !noticed.current.has(next.notice)) {
      noticed.current.add(next.notice);
      tell(next.notice);
    }
  }, []);
  useEffect(() => run(door.screen(), show), [door, run, show]);

  const opened = useCallback((...entries: string[]) => run(door.opened(...entries), show), [door, run, show]);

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
  // Writing takes seconds, and a second press would write the battle anew while the game loads the first.
  const write = (ask: () => Promise<Match>): void => {
    if (busy.current) {
      return;
    }
    busy.current = true;
    setWriting(true);
    run(
      ask().finally(() => {
        busy.current = false;
        setWriting(false);
      }),
      answer,
    );
  };
  const close = (): void => {
    shut();
    // A paid battle is gone from the table: the core lets go of it and rolls the next one. Items that came are
    // told once, and the core lets go of them the same way.
    if (isPaid(shown) || shown?.state === "owed") {
      run(door.seen(), answer);
      run(door.screen(), show);
    }
  };

  return {
    screen,
    slow,
    writing,
    match: shown,
    told,
    dismiss: () => tell(""),
    roll,
    back: () => run(door.back(), show),
    difficulty: (at) => run(door.difficulty(at), show),
    levels: (potential, chaos) => run(door.levels(potential, chaos), show),
    recalculate: (wanted) => run(door.recalculate(wanted), show),
    play: () => write(door.play),
    pretend: (outcome) => run(door.pretend(outcome), answer),
    drop: () => run(door.drop(), answer),
    again: () => write(door.again),
    takeLoss: () => run(door.takeLoss(), answer),
    close,
    refresh: () => run(door.screen(), show),
    opened,
  };
}
