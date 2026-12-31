/* The feats of the open save, on two tabs: those of all play, and one for each civilisation. */
import { type ReactNode, useEffect, useState } from "react";
import { Heading, Pager, Tabs } from "interface";
import type { Door } from "../door.ts";
import type { FeatCard, FeatsPage } from "../values.ts";
import { Card } from "./card.tsx";
import "./feats.css";

const ROOM = 24;
const TABS = [
  { id: "feats", name: "Feats" },
  { id: "civs", name: "By civilisation" },
] as const;

function Grid({ cards, page }: { cards: readonly FeatCard[]; page: number }): ReactNode {
  const shown = cards.slice(page * ROOM, (page + 1) * ROOM);
  return (
    <ul className="feats">
      {shown.map((one) => (
        <Card key={one.name} one={one} />
      ))}
      {Array.from({ length: ROOM - shown.length }, (_, at) => (
        <li key={at} className="no-feat" />
      ))}
    </ul>
  );
}

function Lists({ found }: { found: FeatsPage }): ReactNode {
  const [tab, setTab] = useState<keyof FeatsPage>("feats");
  const [page, setPage] = useState(0);
  const cards = found[tab];
  return (
    <>
      <Heading title="Feats">
        <b className="feat-total">{`${cards.reduce((sum, one) => sum + one.reached, 0)} done`}</b>
      </Heading>
      <Tabs
        label="Kinds of feats"
        tabs={TABS}
        open={tab}
        onOpen={(open) => {
          setTab(open);
          setPage(0);
        }}
      />
      <Grid cards={cards} page={page} />
      <Pager page={page} pages={Math.ceil(cards.length / ROOM)} onPage={setPage} />
    </>
  );
}

export function Feats({ door }: { door: Door }): ReactNode {
  const [found, setFound] = useState<FeatsPage | null>(null);
  const [fault, setFault] = useState("");
  useEffect(() => {
    door.feats().then(setFound, (error: unknown) => setFault(error instanceof Error ? error.message : String(error)));
  }, [door]);
  return found === null ? <output>{fault}</output> : <Lists found={found} />;
}
