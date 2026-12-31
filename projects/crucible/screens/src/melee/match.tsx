/* The battle that was taken into the game: what to do there, and how it ended. */
import type { ReactNode } from "react";
import { Button, Dialog } from "interface";
import { Marks, type Paid, type Payout, Payouts } from "../parts/index.ts";
import type { Match, Pretended } from "../values.ts";
import { civArt } from "./art.ts";
import type { Melee } from "./use-melee.ts";

const PRETENDED: readonly [Pretended, string][] = [
  ["won", "You won"],
  ["lost", "You lost, one enemy had fallen"],
  ["gave up", "You gave up at once"],
  ["no result", "No result"],
];

function paid({ kind, amount, name }: Match["paid"][number]): Paid {
  return kind === "item" ? { kind, name } : { kind, amount, name };
}

/* The two that a win adds, in the words of the list. */
const ON_TOP = ["For the win", "And once more"];

/* Each fallen enemy with what he paid, then what came on top for the win. */
export function rows({ state, fallen, paid: won }: Match): Payout[] {
  return [
    ...fallen.map((each) => ({
      who: `${each.civ} fell`,
      enemy: { name: each.civ, art: civArt(each.art) },
      paid: paid(each.paid),
    })),
    ...won.map((one, index) => ({
      who: state === "owed" ? "Owed to you" : (ON_TOP[index] ?? "For the win"),
      paid: paid(one),
    })),
  ];
}

/* With sample data there is no game, so the player says what it would have said. */
function Sample({ pretend }: { pretend: (outcome: Pretended) => void }): ReactNode {
  return (
    <div className="pretend">
      <p>Sample only. The game says:</p>
      {PRETENDED.map(([outcome, label]) => (
        <Button key={outcome} label={label} look="quiet" onPress={() => pretend(outcome)} />
      ))}
    </div>
  );
}

function Lines({ lines }: { lines: Match["lines"] }): ReactNode {
  return lines.map((line) => (
    <p key={line} className="quiet-words">
      {line}
    </p>
  ));
}

/* A lost battle says first what holds, as what follows is less than was hoped. All else stands below. */
function Said({ match }: { match: Match }): ReactNode {
  const list = rows(match);
  const first = match.state === "lost";
  return (
    <>
      {first ? <Lines lines={match.lines} /> : null}
      {list.length === 0 ? null : <Payouts rows={list} />}
      {match.wins === null ? null : (
        <p className="next-run">
          <Marks count={match.wins.count} of={match.wins.of} what="wins" />
          <span>{match.wins.words}</span>
        </p>
      )}
      {first ? null : <Lines lines={match.lines} />}
    </>
  );
}

/* The game did not say who won, so the player says what becomes of the battle. */
function Undecided({ melee }: { melee: Melee }): ReactNode {
  return (
    <>
      <Button label="Load it again" look="quiet" onPress={melee.again} />
      <Button label="Take it as a loss" look="quiet" onPress={melee.takeLoss} />
    </>
  );
}

/* What can be done about the battle in the state that it is in. */
function Actions({ match, melee }: { match: Match; melee: Melee }): ReactNode {
  if (match.state === "won" || match.state === "lost") {
    return (
      <>
        <Button label={match.state === "won" ? "Play it again" : "Try it again"} look="quiet" onPress={melee.replay} />
        <Button label="Next map" first={true} onPress={melee.close} />
      </>
    );
  }
  if (match.state === "owed") {
    return <Button label="Continue" first={true} onPress={melee.close} />;
  }
  return (
    <>
      <Button label="Back to the table" look="quiet" onPress={melee.close} />
      {match.state === "playing" ? <Button label="Give up on this battle" look="quiet" onPress={melee.drop} /> : null}
      {match.state === "void" ? <Undecided melee={melee} /> : null}
    </>
  );
}

export function MatchDialog({ melee }: { melee: Melee }): ReactNode {
  const { match, close } = melee;
  if (match === null || match.state === "none") {
    return null;
  }
  const out = match.state === "waiting" || match.state === "playing";
  // A result has to be answered: its battle is gone from the table either way. So have items that came, which are
  // told only here.
  const told = match.state === "won" || match.state === "lost" || match.state === "owed";
  const how = told ? { mustAnswer: true as const } : { onClose: close };
  return (
    <Dialog
      // A result is a new dialog, so that the focus goes to what can be done with it.
      key={out ? "out" : match.state}
      title={match.title}
      {...how}
      actions={<Actions match={match} melee={melee} />}
    >
      <Said match={match} />
      {out && match.sample ? <Sample pretend={melee.pretend} /> : null}
    </Dialog>
  );
}
