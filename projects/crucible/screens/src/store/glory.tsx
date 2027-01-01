import { type ReactNode, useEffect, useRef, useState } from "react";
import { Blocks, Button, Facts, Heading, Shelves, Tabs, Ware } from "interface";
import type { Door } from "../door.ts";
import type { Glory, Upgrade } from "../values.ts";
import { UPGRADE_ART } from "./art.ts";
import { worded } from "./worded.ts";
import "./glory.css";

type Kind = "ending" | "endless";
const TABS = [
  { id: "ending", name: "With a mastery" },
  { id: "endless", name: "Endless" },
] as const;
const ACTIONS = ["Buy", "Raise", "Master", "Mastered", "At its highest"];

const art = (one: Upgrade): string => UPGRADE_ART[one.art] ?? "";
const figure = (number: number): ReactNode => (
  <>
    <i className="reward-glory" />
    <b>{number.toLocaleString("en")}</b>
  </>
);

/* How far an upgrade is: a block for each level, or the level of one that has no end. */
function foot(one: Upgrade): ReactNode {
  if (one.max === 0) {
    return `Level ${one.level}`;
  }
  return (
    <Blocks className="glory-blocks" filled={one.level} total={one.max} label={`Level ${one.level} of ${one.max}`} />
  );
}

function standing(one: Upgrade): string {
  if (one.level === 0) {
    return "Not bought yet";
  }
  return one.max === 0 ? `Level ${one.level}` : `Level ${one.level} of ${one.max}`;
}

/* What it gives now, what the next level gives, what every level does, and the mastery if there is one. */
function About({ one, onBuy }: { one: Upgrade; onBuy: () => void }): ReactNode {
  const last = one.mastery === "" ? [] : [{ title: `Mastery: ${one.mastery}`, lines: [one.mastery_text] }];
  const groups = one.spelled.length === 0 ? [] : [{ title: "Which buildings", lines: one.spelled }];
  return (
    <>
      <div className="choose-facts" key={one.id}>
        <Facts
          groups={[
            { title: "Now", lines: [one.now || "Nothing yet"] },
            { title: "Next level", lines: [one.after || "It is at its highest"] },
            { title: one.max === 0 ? "Every level after" : "Every level", lines: [one.every] },
            ...last,
            ...groups,
          ]}
        />
      </div>
      <dl className="price">
        <dt>Price</dt>
        <dd>{one.price === 0 ? <b>None</b> : figure(one.price)}</dd>
      </dl>
      {one.lock === "" ? (
        <Button look="big" label={one.action} sizedFor={ACTIONS} onPress={onBuy} />
      ) : (
        <Button look="big" label={one.action} sizedFor={ACTIONS} unavailable={one.lock} />
      )}
    </>
  );
}

function Upgrades({ found, onBuy }: { found: Glory; onBuy: (id: string) => void }): ReactNode {
  const [chosen, setKind] = useState<Kind>("ending");
  const [page, setPage] = useState(0);
  const [id, setId] = useState("");
  const of = (tab: Kind): Upgrade[] => found.upgrades.filter((one) => (one.max === 0) === (tab === "endless"));
  // A tab is there only once something is in it.
  const tabs = TABS.filter((tab) => of(tab.id).length > 0);
  const kind = of(chosen).length > 0 ? chosen : (tabs[0]?.id ?? chosen);
  const list = of(kind);
  const picked = list.find((one) => one.id === id) ?? list[0];
  if (picked === undefined) {
    return null;
  }
  const open = (next: Kind): void => {
    setKind(next);
    setPage(0);
  };
  return (
    <Shelves
      tabs={<Tabs label="Kinds of upgrades" tabs={tabs} open={kind} onOpen={open} />}
      page={page}
      onPage={setPage}
      name={picked.name}
      head={
        <div className="choose-picked">
          <img className="upgrade-picture" src={art(picked)} alt="" />
          <h2>{picked.name}</h2>
          <p>{standing(picked)}</p>
        </div>
      }
      wares={list.map((one) => (
        <Ware
          key={one.id}
          art={art(one)}
          name={one.name}
          corner={one.price === 0 ? null : figure(one.price)}
          line={one.after || one.now}
          foot={foot(one)}
          picked={one === picked}
          dim={one.lock !== "" && one.price > 0}
          onPick={() => setId(one.id)}
        />
      ))}
    >
      <About one={picked} onBuy={() => onBuy(picked.id)} />
    </Shelves>
  );
}

/** The Glory Store: lasting upgrades, a level at a time. */
export function GloryStore({ door }: { door: Door }): ReactNode {
  const [found, setFound] = useState<Glory | null>(null);
  const [failed, setFailed] = useState("");
  const paying = useRef(false);
  useEffect(() => {
    door.gloryStore().then(setFound, (error: unknown) => setFailed(worded(error)));
  }, [door]);

  // A second press while the first is paid for is not another purchase.
  const buy = (id: string): void => {
    if (paying.current) {
      return;
    }
    paying.current = true;
    void door
      .buyUpgrade(id)
      .then(setFound, (error: unknown) => setFailed(worded(error)))
      .finally(() => {
        paying.current = false;
      });
  };
  const said = failed || (found?.said ?? "");
  return (
    <>
      <Heading title="Glory Store" about="Your lasting edge, a little at a time.">
        {found === null ? undefined : <span className="wallet">{figure(found.glory)}</span>}
      </Heading>
      {said === "" ? null : <p role="alert">{said}</p>}
      {found === null ? null : <Upgrades found={found} onBuy={buy} />}
    </>
  );
}
