import { type ReactNode, useEffect, useRef, useState } from "react";
import { Badge, Button, Card, Facts, Heading, Tile, Tiles } from "interface";
import type { Door } from "../door.ts";
import { civArt } from "../melee/art.ts";
import { Emblem, ShardBar } from "../parts/index.ts";
import type { Offer, Shop } from "../values.ts";
import { worded } from "./worded.ts";
import "../parts/reward.css";
import "../choose/choose.css";
import "./store.css";

const emblem = (offer: Offer): ReactNode => <Emblem name={offer.card.name} art={civArt(offer.card.art)} />;

/* The mark sits on the corner of the emblem, inside the tile. */
const marked = (offer: Offer): ReactNode => (
  <div className="emblem-marked">
    {emblem(offer)}
    {offer.ready ? <Badge sign="new" corner="top" says="Can be unlocked" /> : null}
  </div>
);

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

function Grid({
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
            picture={marked(offer)}
            picked={offer === picked}
            faded={!offer.owned && !offer.ready}
            onPick={() => pick(offer.card.name)}
          >
            <ShardBar toward={offer.toward} cost={shop.cost} ready={offer.ready} owned={offer.owned} />
          </Tile>
        ))}
      </Tiles>
      {picked === undefined ? null : <Picked offer={picked} cost={shop.cost} onUnlock={() => onUnlock(name)} />}
    </div>
  );
}

/** The page Civilisations: every one, with what you hold toward it. */
export function Civilisations({ door }: { door: Door }): ReactNode {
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
    <>
      <Heading title="Civilisations" about="Every enemy you beat can leave you Shards.">
        {shop === null ? undefined : (
          <b className="owned-count">
            {shop.owned} of {shop.offers.length} yours
          </b>
        )}
      </Heading>
      {said === "" ? null : <p role="alert">{said}</p>}
      {shop === null ? null : <Grid shop={shop} name={name} pick={setName} onUnlock={unlock} />}
    </>
  );
}
