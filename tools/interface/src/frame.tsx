import type { ReactNode } from "react";
import { Tip } from "./tip.tsx";
import "./frame.css";

/** A place of the menu can be opened, or says why it cannot. `fresh` marks one that was not opened yet. */
export type MenuEntry = { label: string; count?: { number: number; of: string }; fresh?: boolean } & (
  | { onOpen: () => void; current?: boolean; unavailable?: never }
  | { unavailable: string; onOpen?: never; current?: never }
);

/* Above this the number would not fit its room. */
const MOST = 99;

function Count({ number, of }: { number: number; of: string }): ReactNode {
  return (
    <span className="menu-count">
      <span aria-hidden="true">{number > MOST ? `${MOST}+` : number}</span>
      <span className="unseen">{`${number} ${of}`}</span>
    </span>
  );
}

function Fresh(): ReactNode {
  return (
    <span className="menu-count">
      <span aria-hidden="true">!</span>
      <span className="unseen">new</span>
    </span>
  );
}

function Entry({ label, count, fresh, onOpen, current, unavailable }: MenuEntry): ReactNode {
  const item = {
    type: "button",
    className: "menu-entry",
    "aria-current": current === true ? "page" : undefined,
    "aria-disabled": unavailable !== undefined,
    onClick: onOpen,
  } as const;
  const waiting = count === undefined ? undefined : `${count.number} ${count.of}`;
  const lines = [waiting, unavailable].filter((line) => line !== undefined);
  return (
    <Tip title={lines.length === 0 ? undefined : label} lines={lines}>
      {(host) => (
        <button {...item} {...host}>
          <span className="menu-label" title={label}>
            {label}
          </span>
          {/* The count sits on the corner, so the name keeps its room and its place. */}
          {count === undefined ? null : <Count {...count} />}
          {count === undefined && fresh === true ? <Fresh /> : null}
        </button>
      )}
    </Tip>
  );
}

/** The frame of an app: the side menu on the left, and a pane of parchment on the right for the screen. */
export function Frame({
  title,
  note,
  entries,
  last,
  foot,
  children,
}: {
  title: string;
  note: string;
  entries: readonly MenuEntry[];
  /** Stands apart below the others, such as Exit. */
  last?: MenuEntry;
  foot?: ReactNode;
  children: ReactNode;
}): ReactNode {
  return (
    <div className="frame">
      <nav className="menu" aria-label={title}>
        <p className="logo">
          <b>{title}</b>
          <span>{note}</span>
        </p>
        {entries.map((entry) => (
          <Entry key={entry.label} {...entry} />
        ))}
        {last === undefined ? null : (
          <div className="menu-end">
            <Entry {...last} />
          </div>
        )}
        {foot === undefined ? null : <div className="menu-foot">{foot}</div>}
      </nav>
      <main className="stage">
        <div className="pane">{children}</div>
      </main>
    </div>
  );
}
