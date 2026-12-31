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
      <h3>{board.goal.name}</h3>
      <p>{`${board.goal.text}. ${board.side}.`}</p>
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

function Own({ screen }: { screen: Screen }): ReactNode {
  return (
    <Card label="Your civilisation">
      <h3 className="one-line">Your {screen.own.name}</h3>
      <p>{screen.own.items}</p>
      <p>{screen.own.pieces}</p>
    </Card>
  );
}

function Actions({ screen, melee }: { screen: Screen; melee: Melee }): ReactNode {
  const { count, of, words, tip } = screen.wins;
  const none = screen.board === null ? screen.empty : undefined;
  return (
    <div className="melee-actions">
      <Hint tip={{ title: "Next Crucible run", lines: [tip] }} label={words} className="wins">
        <Marks count={count} of={of} what="wins" />
        <span className="one-line">{words}</span>
      </Hint>
      <Button
        label="Play this map"
        look="big"
        {...(none === undefined ? { onPress: melee.play } : { unavailable: none })}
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

export function Side({ screen, melee }: { screen: Screen; melee: Melee }): ReactNode {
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
        <Own screen={screen} />
      </div>
      <Actions screen={screen} melee={melee} />
    </>
  );
}
