/* What lies over the page: the battle that is out or its end, a pick of boons and a pick of items. */
import type { ReactNode } from "react";
import { Button, Dialog, PickCard } from "interface";
import { rows } from "../melee/match.tsx";
import { isPaid } from "../melee/use-battle.ts";
import { Payouts } from "../parts/index.ts";
import type { Match, Pretended, RunPage } from "../values.ts";
import { Offer } from "./boon.tsx";
import type { Run } from "./use-run.ts";
import "./offer.css";

const PRETENDED: readonly [Pretended, string][] = [
  ["won", "You won"],
  ["lost", "You lost"],
  ["no result", "No result"],
];

function Actions({ match, run }: { match: Match; run: Run }): ReactNode {
  if (isPaid(match)) {
    return <Button label="Continue" first={true} onPress={run.close} />;
  }
  return (
    <>
      <Button label="Back to the run" look="quiet" onPress={run.close} />
      {match.state === "void" ? null : <Button label="Give up on this battle" look="quiet" onPress={run.drop} />}
      {match.state === "void" ? (
        <>
          <Button label="Load it again" look="quiet" onPress={run.again} />
          <Button label="Take it as a loss" look="quiet" onPress={run.takeLoss} />
        </>
      ) : null}
    </>
  );
}

function Battle({ match, run }: { match: Match; run: Run }): ReactNode {
  const how = isPaid(match) ? { mustAnswer: true as const } : { onClose: run.close };
  const list = rows(match);
  return (
    <Dialog key={match.state} title={match.title} {...how} actions={<Actions match={match} run={run} />}>
      {list.length === 0 ? null : <Payouts rows={list} />}
      {match.lines.map((line) => (
        <p key={line} className="quiet-words">
          {line}
        </p>
      ))}
      {match.sample && (match.state === "waiting" || match.state === "void") ? (
        <div className="pretend">
          <p>Sample only. The game says:</p>
          {PRETENDED.map(([outcome, label]) => (
            <Button key={outcome} label={label} look="quiet" onPress={() => run.pretend(outcome)} />
          ))}
        </div>
      ) : null}
    </Dialog>
  );
}

function Boons({ page, run }: { page: RunPage; run: Run }): ReactNode {
  return (
    <Dialog wide={true} mustAnswer={true} title={page.offer_title} actions={<p>{page.offer_note}</p>}>
      <div className="offer">
        {page.offer.map((boon, place) => (
          <Offer
            key={`${boon.name}${boon.gives}`}
            boon={boon}
            onPick={() => run.pick(place)}
            locked={run.picking ? "Picking" : undefined}
          />
        ))}
      </div>
    </Dialog>
  );
}

function Items({ page, run }: { page: RunPage; run: Run }): ReactNode {
  const places = Array.from({ length: page.prizes }, (_, place) => place);
  return (
    <Dialog wide={true} mustAnswer={true} title="The run is won: pick your item" actions={<p>One of them is yours.</p>}>
      <div className="offer">
        {places.map((place) => (
          <PickCard key={place} onPick={() => run.claim(place)}>
            <i className="reward-item" />
            <h3>{`Item ${place + 1}`}</h3>
          </PickCard>
        ))}
      </div>
    </Dialog>
  );
}

/* One at a time: the battle first, then what waits to be picked. */
export function RunDialogs({ run }: { run: Run }): ReactNode {
  const { page, match } = run;
  if (run.told !== "") {
    return (
      <Dialog title="Please note" onClose={run.dismiss} actions={<Button label="Close" onPress={run.dismiss} />}>
        <p>{run.told}</p>
      </Dialog>
    );
  }
  if (match !== null) {
    return <Battle match={match} run={run} />;
  }
  if (page !== null && page.offer.length > 0) {
    return <Boons page={page} run={run} />;
  }
  return page !== null && page.prizes > 0 ? <Items page={page} run={run} /> : null;
}
