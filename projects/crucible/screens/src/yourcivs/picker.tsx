/* One place of your civilisation: the piece in it, to choose its version, to improve or to move to
   the other age, and every
   civilisation's pieces that could take its place. Locking one in goes back. */
import { Choice } from "interface";
import { type ReactNode, useEffect, useState } from "react";
import { techArt } from "../melee/art.ts";
import { Emblem } from "../parts/index.ts";
import type { YourCiv, Option, Place, YourCivs } from "../values.ts";
import { Cost, Room, spoken } from "./complexity.tsx";
import { CivGrid, PickInfo } from "./civ-grid.tsx";
import { LEVELS, Pips, Purse, Tag } from "./parts.tsx";
import type { Civs } from "./use-civs.ts";

const SHORT = "Complexity: ";

/* Above this much to read, only the chosen piece is shown in full. */
const LONG = 400;
const AGES = [
  ["castle", "Castle Age"],
  ["imperial", "Imperial Age"],
] as const;

function Ages({ place, yours, civs }: { place: Place; yours: YourCivs; civs: Civs }): ReactNode {
  const why = place.shut ? "Not open yet" : "Either age: needs Unique Techs level 4";
  const off = place.shut || !yours.any_age;
  return (
    <div className="yc-ages">
      Researched in the
      {AGES.map(([age, words]) => (
        <Choice
          key={age}
          look={age === place.age ? "yc-age on" : "yc-age"}
          chosen={age === place.age}
          off={off}
          tip={off ? { title: why } : undefined}
          onPick={() => civs.setAge(place.key, age)}
        >
          <span className="yc-word">{words}</span>
        </Choice>
      ))}
    </div>
  );
}

function Versions({ place, civs }: { place: Place; civs: Civs }): ReactNode {
  if (place.owned.length === 0) {
    return null;
  }
  return (
    <div className="yc-ages">
      Stands as
      {place.owned.map(({ level, lock, cost }) => (
        <Choice
          key={level}
          look={level === place.level ? "yc-age yc-version on" : "yc-age yc-version"}
          chosen={level === place.level}
          off={lock !== ""}
          tip={lock === "" ? undefined : { title: lock }}
          onPick={() => civs.setVersion(place.key, level)}
        >
          <span className="yc-word">{LEVELS[level]}</span>
          <small>{spoken(cost)}</small>
        </Choice>
      ))}
      {place.owned.map(({ level, lock }) =>
        lock.startsWith(SHORT) ? (
          <Cost key={level} cost={0} short={`${LEVELS[level]} ${lock.slice(SHORT.length).replace(", ", ",\u00a0")}`} />
        ) : null,
      )}
    </div>
  );
}

/* Twice Blessed: one bonus counts twice. */
function Twice({ place, civs }: { place: Place; civs: Civs }): ReactNode {
  if (place.double === "") {
    return null;
  }
  return (
    <div className="yc-ages">
      <Choice
        look="yc-age"
        off={place.double_lock !== ""}
        tip={place.double_lock === "" ? undefined : { title: place.double_lock }}
        onPick={() => civs.twice(place.key)}
      >
        <span className="yc-word">{place.double}</span>
      </Choice>
    </div>
  );
}

function InPlace({ place, yours, civs }: { place: Place; yours: YourCivs; civs: Civs }): ReactNode {
  const { next } = place;
  return (
    <div className="yc-inplace">
      <p>
        <span className={`yc-rar ${place.level}`}>{place.tiers.length === 0 ? "Now" : LEVELS[place.level]}</span>{" "}
        {place.name === "" ? null : <b>{place.name}</b>} {place.text}
      </p>
      <Pips tiers={place.tiers} level={place.level} />
      <Twice place={place} civs={civs} />
      <Versions place={place} civs={civs} />
      {next === null ? null : (
        <>
          <p>
            <span className={`yc-rar ${next.level}`}>{LEVELS[next.level]}</span> {next.text}
          </p>
          <div className="yc-improve">
            {next.lock === "" ? null : <small>{next.lock}</small>}
            <Choice look="yc-lockin yc-end" off={next.lock !== ""} onPick={() => civs.improve(place.key)}>
              <span className="yc-word">Improve</span>
              <span className="yc-shard yc-word">{next.shards}</span>
            </Choice>
          </div>
        </>
      )}
      {place.age === "" ? null : <Ages place={place} yours={yours} civs={civs} />}
    </div>
  );
}

function Piece({
  option,
  on,
  long,
  onPick,
}: {
  option: Option;
  on: boolean;
  long: boolean;
  onPick: () => void;
}): ReactNode {
  const taken = option.lock === "In use";
  return (
    <Choice
      look={on ? "yc-piece on" : "yc-piece"}
      chosen={on}
      tip={long ? { title: option.name || option.tag_name, lines: [option.text] } : undefined}
      onPick={onPick}
    >
      {option.picture === "" ? (
        <Tag kind={option.tag} name={option.tag_name} />
      ) : (
        <span className="yc-icon">
          <Emblem name={option.name} art={techArt(option.picture)} />
        </span>
      )}
      <span className="yc-txt">
        {option.name === "" ? null : <b>{option.name}</b>} {option.text}
      </span>
      {option.current || taken ? <small>{option.current ? "In place" : "In use"}</small> : null}
      <Cost cost={option.cost} short={option.lock.startsWith(SHORT) ? option.lock.slice(SHORT.length) : ""} />
    </Choice>
  );
}

/* What the button says: why the piece cannot go in, or what a press does. */
function lockWords(option: Option | undefined, added: boolean): [boolean, string] {
  if (option === undefined) {
    return [true, "Nothing that fits"];
  }
  if (option.current) {
    return [true, "In place"];
  }
  if (option.lock !== "") {
    return [true, option.lock.replace(SHORT, "")];
  }
  const back = added ? "Take it out" : "Put the civ's own back";
  return [false, option.own ? back : "Lock in"];
}

type SwapProps = {
  place: Place;
  yours: YourCivs;
  options: readonly Option[];
  civs: Civs;
  onBack: () => void;
  onLook: (price: number) => void;
};

/* The grid, the chosen civilisation's pieces that fit under its pick box, and what locks one in. */
function Swap({ place, yours, options, civs, onBack, onLook }: SwapProps): ReactNode {
  const [seen, setSeen] = useState(place.civ);
  const [picked, setPicked] = useState("");
  const civ: YourCiv | undefined = yours.civs.find((each) => each.name === seen);
  if (civ === undefined) {
    return null;
  }
  const mine = options.filter((each) => each.civ === seen);
  const current =
    mine.find((each) => each.key === picked) ??
    mine.find((each) => each.current) ??
    mine.find((each) => each.lock === "") ??
    mine[0];
  const [off, words] = lockWords(current, place.added);
  const long = mine.reduce((sum, each) => sum + each.text.length, 0) > LONG;
  const lockIn = (): void => {
    if (current !== undefined) {
      void civs.swap(place.key, current.key).then((done) => (done ? onBack() : undefined));
    }
  };
  const marks = (each: YourCiv): "" | "has" => (each.name === place.civ ? "has" : "");
  return (
    <div className="yc-starter pick">
      <CivGrid
        civs={yours.civs}
        chosen={civ}
        onChoose={(next) => {
          setSeen(next.name);
          setPicked("");
          onLook(0);
        }}
        marks={marks}
      />
      <PickInfo civ={civ}>
        <Choice look="yc-lockin" off={off} onPick={lockIn}>
          <span className="yc-word">{words}</span>
        </Choice>
      </PickInfo>
      <div className={long ? "yc-pieces long" : "yc-pieces"}>
        {mine.length === 0 ? (
          <p className="yc-none">
            The {civ.name} have no {place.label.toLowerCase()} that fits here.
          </p>
        ) : null}
        {mine.map((each) => (
          <Piece
            key={each.key}
            option={each}
            on={each === current}
            long={long}
            onPick={() => {
              setPicked(each.key);
              onLook(each.current ? 0 : each.cost);
            }}
          />
        ))}
      </div>
    </div>
  );
}

/* A fixed place keeps its own, and says so in place of the grid. */
function Fixed({ shut }: { shut: boolean }): ReactNode {
  return <p className="yc-none">{shut ? "Not open yet. " : ""}This one always stays the civ's own.</p>;
}

export function Picker({
  place,
  yours,
  civs,
  onBack,
}: {
  place: Place;
  yours: YourCivs;
  civs: Civs;
  onBack: () => void;
}): ReactNode {
  const options = civs.options(place.key);
  const [look, setLook] = useState(0);
  useEffect(() => {
    const escape = (event: KeyboardEvent): void => {
      if (event.key === "Escape" && !event.defaultPrevented) {
        onBack();
      }
    };
    addEventListener("keydown", escape);
    return () => removeEventListener("keydown", escape);
  }, [onBack]);
  return (
    <div className="yc yc-picking">
      <div className="yc-head">
        <h2>{place.label}</h2>
        <Room yours={yours} at={place.key} next={look} />
        <Purse yours={yours} />
        <Choice look="yc-lockin yc-back" onPick={onBack}>
          <span className="yc-word">Back</span>
        </Choice>
      </div>
      <InPlace place={place} yours={yours} civs={civs} />
      {place.fixed ? <Fixed shut={place.shut} /> : null}
      {!place.fixed && options !== null ? (
        <Swap place={place} yours={yours} options={options} civs={civs} onBack={onBack} onLook={setLook} />
      ) : null}
    </div>
  );
}
