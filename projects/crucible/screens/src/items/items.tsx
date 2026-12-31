import { type ReactNode, useEffect, useRef, useState } from "react";
import { Button, Facts, Heading, Shelves, Tabs, Ware } from "interface";
import type { Door } from "../door.ts";
import { itemArt } from "../melee/art.ts";
import type { ItemCard, ItemsPage } from "../values.ts";
import "../parts/reward.css";
import "./items.css";

export type ItemsDoor = Pick<Door, "items" | "wear" | "improveItem">;

const level = (one: ItemCard): string =>
  one.group === "unique" && one.rarity !== "" ? "unique" : one.rarity || "none";

function Picture({ one, className, alt = "" }: { one: ItemCard; className: string; alt?: string }): ReactNode {
  const art = itemArt(one.id);
  return art === undefined ? <span className={className} /> : <img className={className} src={art} alt={alt} />;
}

function ware(one: ItemCard, picked: boolean, onPick: () => void): ReactNode {
  const more = one.lines.length === 0 ? "" : ` · ${one.lines.length} more`;
  return (
    <Ware
      key={one.id}
      art={itemArt(one.id) ?? ""}
      name={one.name}
      corner={
        one.worn ? (
          <span className="item-worn">
            <span aria-hidden="true">✓</span>
            <span className="unseen">Put on</span>
          </span>
        ) : null
      }
      line={one.main}
      foot={`${one.word}${more}`}
      tone={`of-${level(one)}`}
      picked={picked}
      onPick={onPick}
    />
  );
}

function Picked({ one, onWear, onImprove }: { one: ItemCard; onWear: () => void; onImprove: () => void }): ReactNode {
  const why = one.rarity === "" ? "Win it in the Grand Melee first" : "The game cannot be given it yet";
  const act = useRef<HTMLSpanElement>(null);
  const improved = useRef(false);
  // At the highest rarity the Improve row goes, with the focus that was on it.
  useEffect(() => {
    if (improved.current && one.next === "") {
      act.current?.querySelector("button")?.focus();
    }
    improved.current = false;
  }, [one]);
  const improve = (): void => {
    improved.current = true;
    onImprove();
  };
  return (
    <>
      <div className="items-facts">
        <Facts
          groups={[
            { title: "Gives", lines: [one.main] },
            ...(one.costs === "" ? [] : [{ title: "In return", lines: [one.costs] }]),
            ...(one.lines.length === 0 ? [] : [{ title: "And also", lines: [...one.lines] }]),
          ]}
        />
      </div>
      {one.next === "" ? null : (
        <div className="improve">
          <span>{one.next}</span>
          <span className="improve-price">
            <i className="reward-shard" aria-hidden="true" />
            <b>{one.price}</b>
            <span className="unseen">Shards</span>
          </span>
          {one.affordable ? (
            <Button look="quiet" label="Improve" onPress={improve} />
          ) : (
            <Button look="quiet" label="Improve" unavailable="Not enough Shards" />
          )}
        </div>
      )}
      <span ref={act} className="items-act">
        {one.wearable || one.worn ? (
          <Button
            look="big"
            label={one.worn ? "Take off" : "Put on"}
            sizedFor={["Put on", "Take off"]}
            onPress={onWear}
          />
        ) : (
          <Button look="big" label="Put on" sizedFor={["Put on", "Take off"]} unavailable={why} />
        )}
      </span>
    </>
  );
}

function Slots({ found }: { found: ItemsPage }): ReactNode {
  return (
    <span className="slots-worn">
      {found.slots.map((id, at) => {
        const one = found.cards.find((card) => card.id === id);
        return one === undefined ? (
          // A free slot has no item to tell it by.
          <i key={`free ${at}`} className="slot-empty" />
        ) : (
          <span key={one.id} className={`of-${level(one)}`} title={one.name}>
            <Picture one={one} className="slot-full" alt={`${one.name} is on`} />
          </span>
        );
      })}
    </span>
  );
}

/* The items of the open save, and what the player does with them. */
function useItems(door: ItemsDoor): {
  found: ItemsPage | null;
  failed: string;
  take: (asked: Promise<ItemsPage>) => void;
} {
  const [state, setState] = useState<{ found: ItemsPage | null; failed: string }>({ found: null, failed: "" });
  const [take] = useState(() => (asked: Promise<ItemsPage>): void => {
    asked.then(
      (found) => setState({ found, failed: "" }),
      (error: unknown) =>
        setState((before) => ({ ...before, failed: error instanceof Error ? error.message : String(error) })),
    );
  });
  useEffect(() => take(door.items()), [door, take]);
  return { ...state, take };
}

/* The open tab, its page and the picked one. A tab or an item that is gone gives way to the first. */
function useChoice(found: ItemsPage | null) {
  const [asked, setTab] = useState("");
  const [page, setPage] = useState(0);
  const [id, setId] = useState("");
  const tabs = found?.tabs ?? [];
  const tab = tabs.find((each) => each.id === asked)?.id ?? tabs[0]?.id ?? "";
  const list = (found?.cards ?? []).filter((one) => one.group === tab);
  const open = (next: string): void => {
    setTab(next);
    setPage(0);
  };
  return { tabs, tab, open, list, page, setPage, setId, picked: list.find((one) => one.id === id) ?? list[0] };
}

export function Items({ door }: { door: ItemsDoor }): ReactNode {
  const { found, failed, take } = useItems(door);
  const { tabs, tab, open, list, page, setPage, setId, picked } = useChoice(found);
  return (
    <>
      <Heading title="Items" about="What you wear goes into your next battle.">
        {found === null ? null : <Slots found={found} />}
      </Heading>
      {failed === "" ? null : <p role="alert">{failed}</p>}
      <Shelves
        tabs={tab === "" ? null : <Tabs label="Kinds of items" tabs={tabs} open={tab} onOpen={open} />}
        wares={list.map((one) => ware(one, one === picked, () => setId(one.id)))}
        page={page}
        onPage={setPage}
        name={picked?.name ?? "Item"}
        head={
          picked === undefined ? null : (
            <div className={`items-picked of-${level(picked)}`}>
              <Picture one={picked} className="item-picture" />
              <h2>{picked.name}</h2>
              <p>{picked.type === "" ? picked.word : `${picked.word} · ${picked.type}`}</p>
            </div>
          )
        }
      >
        {picked === undefined ? null : (
          <Picked
            one={picked}
            onWear={() => take(door.wear(picked.id))}
            onImprove={() => take(door.improveItem(picked.id, picked.rarity))}
          />
        )}
      </Shelves>
    </>
  );
}
