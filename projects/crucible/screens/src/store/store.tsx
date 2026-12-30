import { type ReactNode, useEffect, useRef, useState } from "react";
import { Button, Card, Facts, Frame, Heading, type MenuEntry, Tile, Tiles } from "interface";
import { ArtNotice } from "../art-notice.tsx";
import type { Door } from "../door.ts";
import { civArt } from "../melee/art.ts";
import { Emblem, ShardBar } from "../parts/index.ts";
import type { Offer, Shop } from "../values.ts";
import "../parts/reward.css";
import "../choose/choose.css";
import "./store.css";

const current = (): void => undefined;
const worded = (error: unknown): string => (error instanceof Error ? error.message : String(error));
const ENTRIES: MenuEntry[] = [
  { label: "Civilisations", current: true, onOpen: current },
  { label: "Glory Store", unavailable: "Not built yet." },
  { label: "Crown Shop", unavailable: "Not built yet." },
];

const emblem = (offer: Offer): ReactNode => <Emblem name={offer.card.name} art={civArt(offer.card.art)} />;

function Figure({ name, number }: { name: ReactNode; number: number }): ReactNode {
  return (
    <>
      <dt>{name}</dt>
      <dd>
        <i className="reward-shard" />
        {number}
      </dd>
    </>
  );
}

function Deal({ offer, onUnlock }: { offer: Offer; onUnlock: () => void }): ReactNode {
  if (offer.owned) {
    return <Button look="big" label="Yours" unavailable="You own it already" />;
  }
  const label = `Unlock ${offer.card.name}`;
  return offer.ready ? (
    <Button look="big" label={label} onPress={onUnlock} />
  ) : (
    <Button look="big" label={label} unavailable="Beat them in battle to win their Shards" />
  );
}

/* The picked one: its shield, what it has, what you hold for it, and the button. */
function Picked({ offer, cost, onUnlock }: { offer: Offer; cost: number; onUnlock: () => void }): ReactNode {
  const { card } = offer;
  return (
    <>
      <Card label={card.name}>
        <div className="choose-picked">
          {emblem(offer)}
          <h2>{card.name}</h2>
          <p>{card.about}</p>
        </div>
      </Card>
      <Card label={`What the ${card.name} have`}>
        <div className="choose-facts" key={card.name}>
          <Facts groups={card.topics} />
        </div>
        {offer.owned ? null : (
          <dl className="stock-lines">
            <Figure name={card.name} number={offer.own} />
            <Figure name={`${offer.region}, for any of the region`} number={offer.regional} />
            <Figure name={<b>Needed</b>} number={cost} />
          </dl>
        )}
        <Deal offer={offer} onUnlock={onUnlock} />
      </Card>
    </>
  );
}

function Civilisations({
  shop,
  name,
  pick,
  onUnlock,
}: {
  shop: Shop;
  name: string;
  pick: (name: string) => void;
  onUnlock: (civ: string) => void;
}): ReactNode {
  const picked = shop.offers.find((offer) => offer.card.name === name);
  return (
    <div className="choose">
      <Tiles label="Civilisations" shape="8x7">
        {shop.offers.map((offer) => (
          <Tile
            key={offer.card.name}
            name={offer.card.name}
            picture={emblem(offer)}
            picked={offer === picked}
            faded={!offer.owned && !offer.ready}
            onPick={() => pick(offer.card.name)}
          >
            <ShardBar toward={offer.toward} cost={shop.cost} ready={offer.ready} owned={offer.owned} />
            {offer.ready ? (
              <b className="ready-mark" title="Can be unlocked">
                !
              </b>
            ) : null}
          </Tile>
        ))}
      </Tiles>
      {picked === undefined ? null : <Picked offer={picked} cost={shop.cost} onUnlock={() => onUnlock(name)} />}
    </div>
  );
}

/** The Store of the open save. So far it sells civilisations. */
export function Store({ door, back }: { door: Door; back: () => void }): ReactNode {
  const [shop, setShop] = useState<Shop | null>(null);
  const [name, setName] = useState("");
  const [failed, setFailed] = useState("");
  const paying = useRef(false);
  useEffect(() => {
    door.store().then(
      (found) => {
        setShop(found);
        setName(found.first);
      },
      (error: unknown) => setFailed(worded(error)),
    );
  }, [door]);

  // A second press while the first is paid for is not another purchase.
  const unlock = (civ: string): void => {
    if (paying.current) {
      return;
    }
    paying.current = true;
    void door
      .unlock(civ)
      .then(setShop, (error: unknown) => setFailed(worded(error)))
      .finally(() => {
        paying.current = false;
      });
  };
  const said = failed || (shop?.said ?? "");
  return (
    <Frame
      title="Store"
      note="Spend what your battles earned"
      entries={ENTRIES}
      last={{ label: "Back", onOpen: back }}
      foot={<ArtNotice />}
    >
      <Heading title="Civilisations" about="Every enemy you beat can leave you Shards.">
        {shop === null ? undefined : (
          <b className="owned-count">
            {shop.owned} of {shop.offers.length} yours
          </b>
        )}
      </Heading>
      {said === "" ? null : <p role="alert">{said}</p>}
      {shop === null ? null : <Civilisations shop={shop} name={name} pick={setName} onUnlock={unlock} />}
    </Frame>
  );
}
