import type { ReactNode } from "react";
import { Tip } from "./tip.tsx";
import "./frame.css";

/** A place of the menu can be opened, or says why it cannot. */
export type MenuEntry = { label: string; count?: number } & (
  | { onOpen: () => void; current?: boolean; unavailable?: never }
  | { unavailable: string; onOpen?: never; current?: never }
);

function Entry({ label, count, onOpen, current, unavailable }: MenuEntry): ReactNode {
  const item = {
    type: "button",
    className: "menu-entry",
    "aria-current": current === true ? "page" : undefined,
    "aria-disabled": unavailable !== undefined,
    onClick: onOpen,
  } as const;
  // The count has its room on both sides even when there is none, so the name stays where it is.
  const content = (
    <>
      <span className="menu-room" />
      <span>{label}</span>
      <span className={count === undefined ? "menu-room" : "menu-count"}>{count}</span>
    </>
  );
  if (unavailable === undefined) {
    return <button {...item}>{content}</button>;
  }
  return (
    <Tip title={label} lines={[unavailable]}>
      {(host) => (
        <button {...item} {...host}>
          {content}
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
  foot,
  children,
}: {
  title: string;
  note: string;
  entries: readonly MenuEntry[];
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
        {foot === undefined ? null : <div className="menu-foot">{foot}</div>}
      </nav>
      <main className="stage">
        <div className="pane">{children}</div>
      </main>
    </div>
  );
}
