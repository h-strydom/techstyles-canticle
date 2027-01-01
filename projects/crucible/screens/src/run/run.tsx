/* The page of a run: the theme on top, the five battles, what is held, and the one that is read at the right. */
import { type ReactNode, useState } from "react";
import { Button, Card, Facts, Heading, Stepper } from "interface";
import crown from "../../../../../borrowed/game-art/icons/crown.webp";
import type { RunDoor } from "../door.ts";
import { civArt } from "../melee/art.ts";
import { Emblem, Modifier } from "../parts/index.ts";
import type { RunPage, RunTheme } from "../values.ts";
import { boonArt } from "./art.ts";
import { Held } from "./boon.tsx";
import { Column } from "./column.tsx";
import { Crowns } from "./crowns.tsx";
import { RunDialogs } from "./dialogs.tsx";
import { type Run, useRun } from "./use-run.ts";
import "../parts/reward.css";
import "./run.css";

function Theme({ theme }: { theme: RunTheme }): ReactNode {
  return (
    <section className="run-theme" aria-label={`Theme: ${theme.name}`}>
      <img src={boonArt(theme.art)} alt="" />
      <div>
        <h2>{theme.name}</h2>
        <p>{theme.says}</p>
      </div>
      <div className="run-always">
        {theme.always.length === 0 ? null : <b>In all five</b>}
        {theme.always.map((one) => (
          <Modifier
            key={one.name}
            {...(one.everyone ? { kind: "global" } : { kind: "curse", on: "enemies" })}
            name={one.name}
            text={one.text}
          />
        ))}
      </div>
    </section>
  );
}

function Read({ page, theme, at }: { page: RunPage; theme: RunTheme; at: number }): ReactNode {
  const battle = page.battles[at];
  if (battle === undefined) {
    return null;
  }
  return (
    <Card label={battle.map}>
      <h2>{`${battle.numeral} · ${battle.map}`}</h2>
      <Facts
        groups={[
          { title: battle.goal, lines: [battle.goal_text] },
          { title: "Enemies", lines: [battle.enemies.map((one) => one.name).join(", ")] },
          ...(battle.curses.length === 0 ? [] : [{ title: "Curses", lines: battle.curses.map((one) => one.text) }]),
          { title: "What helps in this run", lines: theme.answers },
        ]}
      />
    </Card>
  );
}

/* Under the columns: you, the boons of the run and what all five bring. */
function Below({ page, prepare }: { page: RunPage; prepare: () => void }): ReactNode {
  return (
    <>
      <div className="run-own">
        <Card label="Your civilisation">
          <div className="run-you">
            <Emblem name={page.civ} art={civArt(page.civ_art)} />
            <h3>{page.civ}</h3>
          </div>
          {/* From the start of the run on, the civilisation and the items are fixed. */}
          {page.fixed ? null : <Button look="quiet" label="Prepare" onPress={prepare} />}
        </Card>
      </div>
      <div className="run-boons">
        <Card label="Boons of this run">
          <h3>Boons of this run</h3>
          <div className="boon-row">
            {page.held.map((boon) => (
              <Held key={`${boon.name}${boon.gives}`} boon={boon} />
            ))}
            {page.slots.map((slot) => (
              <span key={slot} className="boon-empty">
                {slot}
              </span>
            ))}
          </div>
        </Card>
      </div>
      <div className="run-pay">
        <Card label="For all five">
          <h3>For all five</h3>
          <p>
            <img src={crown} alt="" /> Crowns
          </p>
          {page.brings_item && (
            <p>
              <i className="reward-item" /> An item
            </p>
          )}
        </Card>
      </div>
    </>
  );
}

function Go({ page, run }: { page: RunPage; run: Run }): ReactNode {
  const [first = "", ...rest] = page.difficulties;
  return (
    <div className="run-go">
      {page.fixed ? (
        <p>{`Difficulty: ${page.difficulties[page.difficulty] ?? ""}`}</p>
      ) : (
        <Stepper label="Difficulty" steps={[first, ...rest]} at={page.difficulty} onChange={run.difficulty} />
      )}
      {page.said === "" ? null : <p>{page.said}</p>}
      <p>{page.note}</p>
      <Crowns page={page} run={run} />
      <Button
        look="big"
        label={page.action}
        {...(run.writing ? { unavailable: "Being written" } : { onPress: run.play })}
      />
    </div>
  );
}

interface RunProps {
  door: RunDoor;
  prepare: () => void;
  onPaid?: () => void;
}

const nothing = (): void => undefined;

export function RunScreen({ door, prepare, onPaid = nothing }: RunProps): ReactNode {
  const run = useRun(door, onPaid);
  const [chosen, setChosen] = useState<number | null>(null);
  const { page } = run;
  if (page === null) {
    return <output className="waiting-first">Rolling the run</output>;
  }
  const { theme } = page;
  const at = chosen ?? page.stage;
  return (
    <>
      <Heading title="The Crucible" about="Five battles, one after the other. It waits until you are ready.">
        <output className="melee-busy">{page.sample ? "Sample data" : ""}</output>
      </Heading>
      {theme === null ? (
        <p className="run-none">{page.said}</p>
      ) : (
        <div className="run">
          <Theme theme={theme} />
          {page.battles.map((battle, place) => (
            <Column key={battle.numeral} battle={battle} picked={place === at} onPick={() => setChosen(place)} />
          ))}
          <Read page={page} theme={theme} at={at} />
          <Below page={page} prepare={prepare} />
          <Go page={page} run={run} />
        </div>
      )}
      <RunDialogs run={run} />
    </>
  );
}
