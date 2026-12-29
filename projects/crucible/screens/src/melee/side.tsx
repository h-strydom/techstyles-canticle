/* Beside the table: the battle, what a win is about worth, your civilisation, and the buttons. */
import type { ReactNode } from "react";
import { Button, Card, Hint, Stepper } from "interface";
import { Dials, Estimate, Marks, RewardKinds } from "../parts/index.ts";
import type { Board, Screen } from "../values.ts";
import type { Melee } from "./use-melee.ts";

function Battle({ board, screen, melee }: { board: Board; screen: Screen; melee: Melee }): ReactNode {
  const [first = "", ...rest] = screen.difficulties;
  return (
    <Card label="The battle">
      <h2 className="one-line" title={board.map}>
        {board.map}
      </h2>
      <Dials dials={board.dials} />
      <p className="one-line">
        <b className="goal-name">{board.goal.name}</b>: {board.goal.text}
      </p>
      <p className="one-line side-words">{board.side}</p>
      <Stepper label="Difficulty" steps={[first, ...rest]} at={screen.difficulty} onChange={melee.difficulty} />
    </Card>
  );
}

function RewardCard({ board }: { board: Board }): ReactNode {
  const { reward } = board;
  return (
    <Card label="Reward">
      <h3>Reward for a win</h3>
      <Estimate share={reward.share} size="large" about={reward.about} />
      <RewardKinds kinds={reward.kinds} />
      <dl className="moves">
        <dt>▲ Raised by</dt>
        <dd title={reward.raised}>{reward.raised}</dd>
        <dt>▼ Lowered by</dt>
        <dd title={reward.lowered}>{reward.lowered}</dd>
      </dl>
      <p className="loss-words">{reward.loss}</p>
    </Card>
  );
}

function Own({ screen }: { screen: Screen }): ReactNode {
  return (
    <div className="own">
      <Card label="Your civilisation">
        <h3 className="one-line">Your {screen.own.name}</h3>
        <p>{screen.own.items}</p>
        <p>{screen.own.pieces}</p>
      </Card>
    </div>
  );
}

function Wins({ screen }: { screen: Screen }): ReactNode {
  const { count, of, words, tip } = screen.wins;
  return (
    <Hint tip={{ title: "Next Crucible run", lines: [tip] }} label={words} className="wins">
      <Marks count={count} of={of} what="wins" />
      <span className="one-line">{words}</span>
    </Hint>
  );
}

function Actions({ screen, melee }: { screen: Screen; melee: Melee }): ReactNode {
  const none = screen.board === null ? screen.empty : undefined;
  return (
    <>
      <div className="play">
        <Button
          label="Play this map"
          look="big"
          {...(none === undefined ? { onPress: melee.play } : { unavailable: none })}
        />
      </div>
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
    </>
  );
}

export function Side({ screen, melee }: { screen: Screen; melee: Melee }): ReactNode {
  const { board } = screen;
  return (
    <div className="melee-side">
      {board === null ? null : <Battle board={board} screen={screen} melee={melee} />}
      {board === null ? null : <RewardCard board={board} />}
      <Own screen={screen} />
      <Wins screen={screen} />
      <Actions screen={screen} melee={melee} />
    </div>
  );
}
