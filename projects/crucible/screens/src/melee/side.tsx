/* At the right of the table, on its four rows: the goal, the pay, Potential and Chaos, and the buttons. */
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

/* From 0 to the highest that is open. */
const upTo = (most: number): [string, ...string[]] => ["0", ...Array.from({ length: most }, (_, at) => String(at + 1))];

function Levels({ screen, melee }: { screen: Screen; melee: Melee }): ReactNode {
  const { potential, potential_max, potential_tip, chaos, chaos_max, chaos_tip } = screen.levels;
  return (
    <Card label="Potential and Chaos">
      <Hint tip={{ title: "Potential", lines: [potential_tip] }} label="What is Potential?" className="level-name">
        Potential
      </Hint>
      <Stepper
        label="Potential"
        steps={upTo(potential_max)}
        at={potential}
        onChange={(at) => melee.levels(at, chaos)}
      />
      <Hint tip={{ title: "Chaos", lines: [chaos_tip] }} label="What is Chaos?" className="level-name">
        Chaos
      </Hint>
      <Stepper label="Chaos" steps={upTo(chaos_max)} at={chaos} onChange={(at) => melee.levels(potential, at)} />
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
      <div className="side-levels">
        <Levels screen={screen} melee={melee} />
      </div>
      <Actions screen={screen} melee={melee} />
    </>
  );
}
