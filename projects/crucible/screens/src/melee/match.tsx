/* The battle that was taken into the game: what to do there, and how it ended. */
import type { ReactNode } from "react";
import { Button, Dialog } from "interface";
import { Amounts, Marks, type Paid } from "../parts/index.ts";
import type { Match, Pretended } from "../values.ts";
import type { Melee } from "./use-melee.ts";

const PRETENDED: readonly [Pretended, string][] = [
  ["won", "You won"],
  ["lost", "You lost after a fight"],
  ["gave up", "You gave up at once"],
  ["no result", "No result"],
];

function paid({ kind, amount, of }: Match["paid"][number]): Paid {
  if (kind === "item") {
    return { kind, name: "An item" };
  }
  return of === "" ? { kind, amount } : { kind, amount, of };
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

function Said({ match }: { match: Match }): ReactNode {
  return (
    <>
      {match.paid.length === 0 ? null : <Amounts paid={match.paid.map(paid)} />}
      {match.wins === null ? null : (
        <p>
          <Marks count={match.wins.count} of={match.wins.of} what="wins" />
        </p>
      )}
      {match.lines.map((line) => (
        <p key={line}>{line}</p>
      ))}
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
    return <Button label="Roll the next map" onPress={melee.close} />;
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
  return (
    <Dialog
      // A result is a new dialog, so that the focus goes to what can be done with it.
      key={out ? "out" : match.state}
      title={match.title}
      onClose={close}
      actions={<Actions match={match} melee={melee} />}
    >
      <Said match={match} />
      {out && match.sample ? <Sample pretend={melee.pretend} /> : null}
    </Dialog>
  );
}
