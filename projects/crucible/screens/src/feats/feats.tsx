/* The feats of the open save: those of all play, one for each civilisation, and the achievements. */
import { type ReactNode, useCallback, useEffect, useState } from "react";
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

interface GridProps {
  cards: readonly FeatCard[];
  page: number;
  claim: (feat: string) => void;
}

function Grid({ cards, page, claim }: GridProps): ReactNode {
  const shown = cards.slice(page * ROOM, (page + 1) * ROOM);
  return (
    <ul className="feats">
      {shown.map((one) => (
        <Card key={one.id} one={one} claim={claim} />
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

/* A tab says how many of its feats wait for a click. */
function tabsOf(found: FeatsPage): { id: keyof FeatsPage; name: string }[] {
  const shown = found.achievements.length === 0 ? TABS.slice(0, 2) : TABS;
  return shown.map(({ id, name }) => {
    const due = id === "achievements" ? 0 : found[id].filter((one) => one.due).length;
    return { id, name: due === 0 ? name : `${name} (${due})` };
  });
}

function Lists({ found, claim }: { found: FeatsPage; claim: (feat: string) => void }): ReactNode {
  const [tab, setTab] = useState<keyof FeatsPage>("feats");
  const [page, setPage] = useState(0);
  return (
    <>
      <Heading title="Feats">
        <b className="feat-total">{total(found, tab)}</b>
      </Heading>
      <Tabs
        label="Kinds of feats"
        tabs={tabsOf(found)}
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
          <Grid cards={found[tab]} page={page} claim={claim} />
          <Pager page={page} pages={Math.ceil(found[tab].length / ROOM)} onPage={setPage} />
        </>
      )}
    </>
  );
}

export function Feats({ door, onClaim }: { door: Door; onClaim: () => void }): ReactNode {
  const [found, setFound] = useState<FeatsPage | null>(null);
  const [fault, setFault] = useState("");
  const failed = useCallback((error: unknown) => setFault(error instanceof Error ? error.message : String(error)), []);
  useEffect(() => {
    door.feats().then(setFound, failed);
  }, [door, failed]);
  const claim = (feat: string): void => {
    door.claim(feat).then((page) => {
      setFound(page);
      onClaim();
    }, failed);
  };
  return found === null || fault !== "" ? <output>{fault}</output> : <Lists found={found} claim={claim} />;
}
