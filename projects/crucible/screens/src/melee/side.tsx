/* At the right of the table, on its four rows: the goal, the pay, your civilisation, and the buttons. */
import type { ReactNode } from "react";
import { Button, Card, Hint, Stepper } from "interface";
import { Marks, OddsBar, PayKinds } from "../parts/index.ts";
import type { Board, Screen } from "../values.ts";
import type { Melee } from "./use-melee.ts";

function Goal({ board, screen, melee }: { board: Board; screen: Screen; melee: Melee }): ReactNode {
  const [first = "", ...rest] = screen.difficulties;
  return (
    <Card label="Goal">
      <h3 className="one-line">{board.goal.line}</h3>
      <p>{board.goal.text}</p>
      <div className="card-end">
        <Stepper label="Difficulty" steps={[first, ...rest]} at={screen.difficulty} onChange={melee.difficulty} />
      </div>
    </Card>
  );
}

function Pay({ board }: { board: Board }): ReactNode {
  const { reward } = board;
  return (
    <Card label="Reward">
      <h3>{reward.title}</h3>
      <PayKinds kinds={reward.shares} />
      <OddsBar shares={reward.shares} label={reward.odds} />
      <p className="card-end">
        <b>{reward.win}</b>
      </p>
    </Card>
  );
}

function Own({ screen, onChange }: { screen: Screen; onChange: () => void }): ReactNode {
  const { name, unit, items, pieces, change, lock } = screen.own;
  return (
    <Card label="Your civilisation">
      <h3 className="one-line">Your {name}</h3>
      {unit === "" ? null : <p className="one-line">Unique unit: {unit}</p>}
      <p>{pieces}</p>
      {items === "" ? null : <p className="one-line">{items}</p>}
      {change ? (
        <div className="card-end">
          <Button
            label="Change your civilisation"
            look="quiet"
            {...(lock === "" ? { onPress: onChange } : { unavailable: lock })}
          />
        </div>
      ) : null}
    </Card>
  );
}

function Wins({ wins }: { wins: Screen["wins"] }): ReactNode {
  if (wins === null) {
    return null;
  }
  const { count, of, words, tip } = wins;
  return (
    <Hint tip={{ title: "Next Crucible run", lines: [tip] }} label={words} className="wins">
      <Marks count={count} of={of} what="wins" />
      <span className="one-line">{words}</span>
    </Hint>
  );
}

function Actions({ screen, melee }: { screen: Screen; melee: Melee }): ReactNode {
  const none = screen.board === null ? screen.empty : undefined;
  const written = melee.writing ? "Being written" : none;
  return (
    <div className="melee-actions">
      <Wins wins={screen.wins} />
      <Button
        label="Play this map"
        look="big"
        {...(written === undefined ? { onPress: melee.play } : { unavailable: written })}
      />
      <div className="rolls">
        <Button
          label="Last map"
          look="quiet"
          {...(screen.can_bring_back ? { onPress: melee.back } : { unavailable: "There is no map before this one" })}
        />
        <Button
          label="Roll again"
          look="quiet"
          {...(none === undefined ? { onPress: melee.roll } : { unavailable: none })}
        />
      </div>
    </div>
  );
}

export function Side({ screen, melee, onChange }: { screen: Screen; melee: Melee; onChange: () => void }): ReactNode {
  const { board } = screen;
  return (
    <>
      {board === null ? null : (
        <>
          <div className="side-goal">
            <Goal board={board} screen={screen} melee={melee} />
          </div>
          <div className="side-pay">
            <Pay board={board} />
          </div>
        </>
      )}
      <div className="side-own">
        <Own screen={screen} onChange={onChange} />
      </div>
      <Actions screen={screen} melee={melee} />
    </>
  );
}
