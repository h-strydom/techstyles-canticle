import { type ReactNode, useEffect, useRef, useState } from "react";
import { Blocks, Button, Dialog, Facts, Heading, Shelves, Tabs, Ware } from "interface";
import crown from "../../../../../borrowed/game-art/icons/crown.webp";
import type { Door } from "../door.ts";
import type { CrownShop, CrownUpgrade } from "../values.ts";
import { CROWN_ART } from "./crown-art.ts";
import { worded } from "./worded.ts";
import "./glory.css";

const ACTIONS = ["Buy", "Raise", "At its highest"];

const art = (one: CrownUpgrade): string => CROWN_ART[one.art] ?? "";
const figure = (number: number): ReactNode => (
  <>
    <img className="crown-sign" src={crown} alt="Crowns" />
    <b>{number.toLocaleString("en")}</b>
  </>
);

function standing(one: CrownUpgrade): string {
  if (one.level > 0) {
    return `Level ${one.level} of ${one.max}`;
  }
  return one.max === 1 ? "One time, for good" : `${one.max} levels`;
}

/* Second Thoughts pays Glory back, which takes what the Glory Store sold. It is asked first. */
function Refund({ amount, onRefund }: { amount: number; onRefund: () => void }): ReactNode {
  const [asked, setAsked] = useState(false);
  if (amount === 0) {
    return null;
  }
  const words = `Refund ${amount.toLocaleString("en")} Glory`;
  return (
    <>
      <Button look="quiet" label={words} onPress={() => setAsked(true)} />
      {asked ? (
        <Dialog
          title="Refund the Glory Store"
          onClose={() => setAsked(false)}
          actions={
            <>
              <Button label="Keep it" look="quiet" onPress={() => setAsked(false)} />
              <Button
                label={words}
                onPress={() => {
                  setAsked(false);
                  onRefund();
                }}
              />
            </>
          }
        >
          <p>Every upgrade of the Glory Store goes back to nothing.</p>
        </Dialog>
      ) : null}
    </>
  );
}

/* What it gives now, what the next level gives and what every level gives. */
function About({ one, onBuy, onRefund }: { one: CrownUpgrade; onBuy: () => void; onRefund: () => void }): ReactNode {
  return (
    <>
      <div className="choose-facts" key={one.id}>
        <Facts
          groups={[
            { title: "Now", lines: [one.now || "Not yours yet"] },
            { title: one.level === 0 ? "You get" : "Next level", lines: [one.after || "It is at its highest"] },
            ...(one.max === 1 ? [] : [{ title: "Every level", lines: one.every }]),
          ]}
        />
      </div>
      <dl className="price">
        <dt>Price</dt>
        <dd>{one.price === 0 ? <b>None</b> : figure(one.price)}</dd>
      </dl>
      {one.note === "" ? null : <p>{one.note}</p>}
      <Refund amount={one.refund} onRefund={onRefund} />
      {one.lock === "" ? (
        <Button look="big" label={one.action} sizedFor={ACTIONS} onPress={onBuy} />
      ) : (
        <Button look="big" label={one.action} sizedFor={ACTIONS} unavailable={one.lock} />
      )}
    </>
  );
}

function Upgrades({
  found,
  onBuy,
  onRefund,
}: {
  found: CrownShop;
  onBuy: (id: string) => void;
  onRefund: () => void;
}): ReactNode {
  const [chosen, setTab] = useState("");
  const [page, setPage] = useState(0);
  const [id, setId] = useState("");
  const tabs = found.tabs.map((each) => ({ id: each.lines[0] ?? "", name: each.title }));
  const tab = tabs.find((each) => each.id === chosen)?.id ?? tabs[0]?.id ?? "";
  const list = found.upgrades.filter((one) => one.tab === tab);
  const picked = list.find((one) => one.id === id) ?? list[0];
  if (picked === undefined) {
    return null;
  }
  const open = (next: string): void => {
    setTab(next);
    setPage(0);
  };
  return (
    <Shelves
      tabs={<Tabs label="Kinds of upgrades" tabs={tabs} open={tab} onOpen={open} />}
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
          foot={
            <Blocks
              className="glory-blocks"
              filled={one.level}
              total={one.max}
              label={`Level ${one.level} of ${one.max}`}
            />
          }
          picked={one === picked}
          dim={one.lock !== "" && one.price > 0}
          onPick={() => setId(one.id)}
        />
      ))}
    >
      <About one={picked} onBuy={() => onBuy(picked.id)} onRefund={onRefund} />
    </Shelves>
  );
}

/** The Crown Shop: what only a finished run pays for. */
export function CrownShopPage({ door }: { door: Door }): ReactNode {
  const [found, setFound] = useState<CrownShop | null>(null);
  const [failed, setFailed] = useState("");
  const paying = useRef(false);
  useEffect(() => {
    door.crownShop().then(setFound, (error: unknown) => setFailed(worded(error)));
  }, [door]);

  // A second press while the first is paid for is not another purchase.
  const act = (ask: () => Promise<CrownShop>): void => {
    if (paying.current) {
      return;
    }
    paying.current = true;
    void ask()
      .then(setFound, (error: unknown) => setFailed(worded(error)))
      .finally(() => {
        paying.current = false;
      });
  };
  const said = failed || (found?.said ?? "");
  return (
    <>
      <Heading title="Crown Shop" about="Finish a run, earn Crowns.">
        {found === null ? undefined : <span className="wallet">{figure(found.crowns)}</span>}
      </Heading>
      {said === "" ? null : <p role="alert">{said}</p>}
      {found === null ? null : (
        <Upgrades
          found={found}
          onBuy={(id) => act(() => door.buyCrown(id))}
          onRefund={() => act(() => door.refund())}
        />
      )}
    </>
  );
}
