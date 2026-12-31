/* The feats of the open save: those of all play, one for each civilisation, and the achievements. */
import { type ReactNode, useEffect, useState } from "react";
import { Heading, Pager, Tabs } from "interface";
import type { Door } from "../door.ts";
import type { FeatCard, FeatsPage } from "../values.ts";
import { Card } from "./card.tsx";
import { Goals } from "./goals.tsx";
import "./feats.css";

const ROOM = 24;
const TABS = [
  { id: "feats", name: "Feats" },
  { id: "civs", name: "By civilisation" },
  { id: "achievements", name: "Achievements" },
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

function total(found: FeatsPage, tab: keyof FeatsPage): string {
  if (tab === "achievements") {
    return `${found.achievements.filter((one) => one.done).length} of ${found.achievements.length} done`;
  }
  return `${found[tab].reduce((sum, one) => sum + one.reached, 0)} done`;
}

function Lists({ found }: { found: FeatsPage }): ReactNode {
  const [tab, setTab] = useState<keyof FeatsPage>("feats");
  const [page, setPage] = useState(0);
  return (
    <>
      <Heading title="Feats">
        <b className="feat-total">{total(found, tab)}</b>
      </Heading>
      <Tabs
        label="Kinds of feats"
        tabs={found.achievements.length === 0 ? TABS.slice(0, 2) : TABS}
        open={tab}
        onOpen={(open) => {
          setTab(open);
          setPage(0);
        }}
      />
      {tab === "achievements" ? (
        <Goals goals={found.achievements} />
      ) : (
        <>
          <Grid cards={found[tab]} page={page} />
          <Pager page={page} pages={Math.ceil(found[tab].length / ROOM)} onPage={setPage} />
        </>
      )}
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
