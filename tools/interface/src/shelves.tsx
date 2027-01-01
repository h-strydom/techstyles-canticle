import type { ReactNode } from "react";
import { Card } from "./card.tsx";
import { Pager } from "./pager.tsx";
import "./shelves.css";

/** How many wares one page holds: three in a row, six rows. */
const ON_A_PAGE = 18;

/** A thing on the shelves: its picture at the left; its name, what stands in the corner, a line or two and a foot. */
export function Ware({
  art,
  name,
  corner,
  line,
  foot,
  picked,
  dim = false,
  tone = "",
  onPick,
}: {
  art: string;
  name: string;
  corner: ReactNode;
  line: string;
  foot: ReactNode;
  picked: boolean;
  /** Out of reach for now. It can still be looked at. */
  dim?: boolean;
  /** A class of the app, such as for a rarity, that colours the name and the picture. */
  tone?: string;
  onPick: () => void;
}): ReactNode {
  return (
    <button
      type="button"
      className={["ware", dim ? "dim" : "", tone].filter(Boolean).join(" ")}
      aria-pressed={picked}
      onClick={onPick}
    >
      <img src={art} alt="" />
      <b>{name}</b>
      <span className="ware-corner">{corner}</span>
      <span className="ware-line" title={line}>
        {line}
      </span>
      <span className="ware-foot">{foot}</span>
    </button>
  );
}

/** A page of wares with the picked one beside them: tabs above, pages below. Every page has the same eighteen places,
 * so nothing moves from one to the next. */
export function Shelves({
  tabs,
  wares,
  page,
  onPage,
  name,
  head,
  children,
}: {
  tabs: ReactNode;
  /** All of the open tab, each a Ware with its key. */
  wares: readonly ReactNode[];
  page: number;
  onPage: (page: number) => void;
  /** Of the picked one. */
  name: string;
  /** Its picture and name, in the upper card at the right. */
  head: ReactNode;
  /** What it does and what can be done with it, in the lower one. */
  children: ReactNode;
}): ReactNode {
  const shown = wares.slice(page * ON_A_PAGE, (page + 1) * ON_A_PAGE);
  const empty = Array.from({ length: ON_A_PAGE - shown.length }, (_, at) => at);
  return (
    <div className="shelves">
      <div className="shelves-tabs">{tabs}</div>
      {shown}
      {empty.map((at) => (
        <div key={at} className="no-ware" />
      ))}
      <div className="shelves-pages">
        <Pager page={page} pages={Math.max(1, Math.ceil(wares.length / ON_A_PAGE))} onPage={onPage} />
      </div>
      <div className="shelves-head">
        <Card label={name}>{head}</Card>
      </div>
      <div className="shelves-about">
        <Card label="What it does">{children}</Card>
      </div>
    </div>
  );
}
