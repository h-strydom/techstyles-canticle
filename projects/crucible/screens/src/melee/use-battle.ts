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
  /** Whether the core has said once whether a battle is out. */
  known: boolean;
  shown: Match | null;
  /** The last word about a battle that is out and has no result, or nothing when there is none. */
  out: Match | null;
  /** How many questions in a row got no answer. */
  failed: number;
}

const NONE: State = { known: true, shown: null, out: null, failed: 0 };
/* On opening a page, nothing is known yet. */
const UNKNOWN: State = { ...NONE, known: false };

function told(match: Match): State {
  return match.state === "none" ? NONE : { ...NONE, shown: match, out: match.watch ? match : null };
}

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
    return { known: true, shown: match, out, failed: 0 };
  }
  return { known: true, shown: open ? (match.state === "none" ? null : match) : state.shown, out, failed: 0 };
}

function unanswered(state: State, message: string): State {
  const failed = state.failed + 1;
  if (failed < PATIENCE || state.out === null) {
    return { ...state, failed };
  }
  const trouble = `No answer about the battle: ${message} Still trying.`;
  const troubled = { ...state.out, lines: [...state.out.lines, trouble] };
  // It opens by itself once. After that it only shows in a dialog that is open.
  const shown = failed === PATIENCE || isUnderWay(state.shown) ? troubled : state.shown;
  return { ...state, shown, failed };
}

export function useBattle(door: Pick<Door, "match">, sample: boolean): Battle {
  const [state, setState] = useState(UNKNOWN);
  const answer = useCallback((match: Match) => setState(told(match)), []);

  const ask = useCallback((): void => {
    door.match().then(
      // The first word is that of a battle of an earlier start of the app: its result shows, or it is waited for.
      (match) => setState((now) => (now.known ? heard(now, match) : told(match))),
      (error: unknown) => setState((now) => unanswered(now, error instanceof Error ? error.message : String(error))),
    );
  }, [door]);

  useEffect(ask, [ask]);

  useEffect(() => {
    if (state.known && (state.out === null || sample)) {
      return () => undefined;
    }
    // Each answer, and each silence, changes the state, and so the next question follows.
    const timer = setTimeout(ask, AGAIN);
    return () => clearTimeout(timer);
  }, [ask, sample, state]);

  const close = useCallback(() => setState((now) => ({ ...now, shown: null })), []);
  return { shown: state.shown, answer, close };
}
