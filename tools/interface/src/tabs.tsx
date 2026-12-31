import type { KeyboardEvent, ReactNode } from "react";
import "./tabs.css";

const STEPS: Record<string, number> = { ArrowLeft: -1, ArrowRight: 1 };

/** Two or more lists in one place. All tabs are equally wide, and the open one is red. The arrow keys go from tab to
 * tab, and the Tab key past them all. */
export function Tabs<T extends string>({
  label,
  tabs,
  open,
  onOpen,
}: {
  label: string;
  tabs: readonly { id: T; name: string }[];
  open: T;
  onOpen: (id: T) => void;
}): ReactNode {
  const turn = (event: KeyboardEvent<HTMLButtonElement>, from: number): void => {
    const step = STEPS[event.key];
    const next = step === undefined ? undefined : tabs[(from + step + tabs.length) % tabs.length];
    if (next === undefined) {
      return;
    }
    event.preventDefault();
    const row = event.currentTarget.parentElement;
    row?.querySelectorAll("button")[tabs.indexOf(next)]?.focus();
    onOpen(next.id);
  };
  return (
    <div className="tabs" role="tablist" aria-label={label}>
      {tabs.map(({ id, name }, at) => (
        <button
          type="button"
          role="tab"
          key={id}
          aria-selected={id === open}
          tabIndex={id === open ? 0 : -1}
          onClick={() => onOpen(id)}
          onKeyDown={(event) => turn(event, at)}
        >
          <span>{name}</span>
        </button>
      ))}
    </div>
  );
}
