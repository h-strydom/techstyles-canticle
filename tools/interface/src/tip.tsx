import { type KeyboardEvent, type ReactNode, use, useId } from "react";
import { InControl } from "./inside.ts";
import "./tip.css";

export interface TipText {
  title: string;
  lines?: readonly string[];
}

/** What the element that has a tooltip takes over. */
export interface TipHost {
  "aria-describedby": string | undefined;
  onPointerEnter: () => void;
  onPointerLeave: () => void;
  onFocus: () => void;
  onBlur: () => void;
  onKeyDown: (event: KeyboardEvent) => void;
}

/**
 * A tooltip on hover and on keyboard focus. Escape hides it. `children` must be one element that can take focus.
 * Without a title there is no bubble, and the element stays the same one, so it keeps the focus.
 */
export function Tip({
  title,
  lines = [],
  children,
}: {
  title?: string | undefined;
  lines?: readonly string[];
  children: (host: TipHost) => ReactNode;
}): ReactNode {
  const id = useId();
  const bubble = (): HTMLElement | null => document.getElementById(id);
  const show = (on: boolean): void => {
    bubble()?.togglePopover(on);
  };
  return (
    <span className="tip-wrap">
      {children({
        "aria-describedby": title === undefined ? undefined : id,
        onPointerEnter: () => show(true),
        onPointerLeave: () => show(false),
        onFocus: () => show(true),
        onBlur: () => show(false),
        onKeyDown: (event) => {
          if (event.key === "Escape" && bubble()?.matches(":popover-open") === true) {
            // Only the tooltip goes, not the dialog around it.
            event.preventDefault();
            show(false);
          }
        },
      })}
      {title === undefined ? null : (
        <span className="tip" role="tooltip" id={id} popover="manual">
          <b>{title}</b>
          {lines.map((line) => (
            <span key={line}>{line}</span>
          ))}
        </span>
      )}
    </span>
  );
}

/**
 * Something that is only read, with a tooltip: it can be reached with Tab, and nothing happens on a press. Inside
 * a part that is pressed as a whole it has no stop of its own, and its tooltip opens on hover.
 */
export function Hint({
  tip,
  label,
  className,
  children,
}: {
  tip: TipText;
  /** What a screen reader says for it. */
  label: string;
  className: string;
  children: ReactNode;
}): ReactNode {
  const inControl = use(InControl);
  return (
    <Tip {...tip}>
      {(host) => (
        <span className={className} role="note" aria-label={label} tabIndex={inControl ? undefined : 0} {...host}>
          {children}
        </span>
      )}
    </Tip>
  );
}
