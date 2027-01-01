/* The battle that is out: it is asked about until it has a result, whatever else is pressed meanwhile. */
import { useCallback, useEffect, useState } from "react";
import type { Door } from "../door.ts";
import type { Match } from "../values.ts";

/* The game writes its file every few seconds, and looking more often gets in its way. */
const AGAIN = 5000;
/* So many questions without an answer are one too many to keep to oneself. */
const PATIENCE = 3;

export interface Battle {
  /** What the dialog shows, or nothing. */
  shown: Match | null;
  /** Takes the answer to something that the player did. */
  answer: (match: Match) => void;
  close: () => void;
}

interface State {
  shown: Match | null;
  /** The last word about a battle that is out and has no result, or nothing when there is none. */
  out: Match | null;
  /** How many questions in a row got no answer. */
  failed: number;
}

const NONE: State = { shown: null, out: null, failed: 0 };

export function isPaid(match: Match | null): boolean {
  return match?.state === "won" || match?.state === "lost";
}

function isUnderWay(match: Match | null): boolean {
  return match?.state === "waiting" || match?.state === "playing";
}

/* What comes without being asked for by a press. A result always shows, and so does a match that ended without one,
   once. Everything else only refreshes a dialog about the battle that is open already. */
function heard(state: State, match: Match): State {
  const out = match.watch ? match : null;
  const news = isPaid(match) || (match.state === "void" && state.out?.state !== "void");
  const open = isUnderWay(state.shown) || state.shown?.state === "void";
  if (news) {
    return { shown: match, out, failed: 0 };
  }
  return { shown: open ? (match.state === "none" ? null : match) : state.shown, out, failed: 0 };
}

function unanswered(state: State, message: string): State {
  const failed = state.failed + 1;
  if (failed < PATIENCE || state.out === null) {
    return { ...state, failed };
  }
  const trouble = `No answer about the battle: ${message} Still trying.`;
  const told = { ...state.out, lines: [...state.out.lines, trouble] };
  // It opens by itself once. After that it only shows in a dialog that is open.
  const shown = failed === PATIENCE || isUnderWay(state.shown) ? told : state.shown;
  return { ...state, shown, failed };
}

export function useBattle(door: Door, sample: boolean): Battle {
  const [state, setState] = useState(NONE);
  const answer = useCallback((match: Match) => {
    setState(match.state === "none" ? NONE : { shown: match, out: match.watch ? match : null, failed: 0 });
  }, []);

  // A battle of an earlier start of the app: its result is shown, or it is waited for.
  useEffect(() => {
    door.match().then(
      (match) => (match.state === "none" ? undefined : answer(match)),
      () => undefined,
    );
  }, [door, answer]);

  useEffect(() => {
    if (state.out === null || sample) {
      return () => undefined;
    }
    const ask = (): void => {
      door.match().then(
        (match) => setState((now) => heard(now, match)),
        (error: unknown) => setState((now) => unanswered(now, error instanceof Error ? error.message : String(error))),
      );
    };
    // Each answer, and each silence, changes the state, and so the next question follows.
    const timer = setTimeout(ask, AGAIN);
    return () => clearTimeout(timer);
  }, [door, sample, state]);

  const close = useCallback(() => setState((now) => ({ ...now, shown: null })), []);
  return { shown: state.shown, answer, close };
}
