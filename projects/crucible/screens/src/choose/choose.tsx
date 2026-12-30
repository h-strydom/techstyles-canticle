import { type ReactNode, useEffect, useRef, useState } from "react";
import { Button, Card, Facts, Heading, Tile, Tiles } from "interface";
import type { Door } from "../door.ts";
import { civArt } from "../melee/art.ts";
import { Emblem } from "../parts/index.ts";
import type { Choice, CivCard } from "../values.ts";
import "./choose.css";

const emblem = (civ: CivCard): ReactNode => <Emblem name={civ.name} art={civArt(civ.art)} />;

/* The picked one: its shield, and below it what it has and the button that takes it. */
function Picked({ civ, onLock }: { civ: CivCard; onLock: () => void }): ReactNode {
  return (
    <>
      <Card label={civ.name}>
        <div className="choose-picked">
          {emblem(civ)}
          <h2>{civ.name}</h2>
          <p>{civ.about}</p>
        </div>
      </Card>
      <Card label={`What the ${civ.name} have`}>
        <div className="choose-facts" key={civ.name}>
          <Facts groups={civ.topics} />
        </div>
        <Button look="big" label={`Lock in ${civ.name}`} onPress={onLock} />
      </Card>
    </>
  );
}

/** New game: every civilisation, one picked, and Lock in starts a save with it. */
export function Choose({ door, onLock }: { door: Door; onLock: (civ: string) => Promise<unknown> }): ReactNode {
  const [choice, setChoice] = useState<Choice | null>(null);
  const [name, setName] = useState("");
  const [failed, setFailed] = useState("");
  const locking = useRef(false);
  useEffect(() => {
    door.civs().then(
      (found) => {
        setChoice(found);
        setName(found.first);
      },
      (error: unknown) => setFailed(error instanceof Error ? error.message : String(error)),
    );
  }, [door]);
  const picked = choice?.civs.find((civ) => civ.name === name);

  // A second press while the save is made would make a second one.
  const lock = (civ: string): void => {
    if (!locking.current) {
      locking.current = true;
      void onLock(civ).finally(() => {
        locking.current = false;
      });
    }
  };
  return (
    <>
      <Heading title="Choose your civilisation" about="Your main one. The others you unlock with Shards." />
      {failed === "" ? null : <p role="alert">{failed}</p>}
      {choice === null || picked === undefined ? null : (
        <div className="choose">
          <Tiles label="Civilisations" shape="8x7">
            {choice.civs.map((civ) => (
              <Tile
                key={civ.name}
                name={civ.name}
                picture={emblem(civ)}
                picked={civ === picked}
                onPick={() => setName(civ.name)}
              />
            ))}
          </Tiles>
          <Picked civ={picked} onLock={() => lock(picked.name)} />
        </div>
      )}
    </>
  );
}
