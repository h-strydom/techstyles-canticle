import { type KeyboardEvent, type ReactNode, useId } from "react";
import "./tip.css";

export interface TipText {
  title: string;
  lines?: readonly string[];
}

/** What the element that has a tooltip takes over. */
export interface TipHost {
  "aria-describedby": string;
  onPointerEnter: () => void;
  onPointerLeave: () => void;
  onFocus: () => void;
  onBlur: () => void;
  onKeyDown: (event: KeyboardEvent) => void;
}

/** A tooltip on hover and on keyboard focus. Escape hides it. `children` must be one element that can take focus. */
export function Tip({ title, lines = [], children }: TipText & { children: (host: TipHost) => ReactNode }): ReactNode {
  const id = useId();
  const bubble = (): HTMLElement | null => document.getElementById(id);
  const show = (on: boolean): void => {
    bubble()?.togglePopover(on);
  };
  return (
    <span className="tip-wrap">
      {children({
        "aria-describedby": id,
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
      <span className="tip" role="tooltip" id={id} popover="manual">
        <b>{title}</b>
        {lines.map((line) => (
          <span key={line}>{line}</span>
        ))}
      </span>
    </span>
  );
}

/**
 * Something that is only read, with a tooltip: it can be reached with Tab, and nothing happens on a press. Do not
 * put it inside a button.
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
  return (
    <Tip {...tip}>
      {(host) => (
        // oxlint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- its tooltip must open from the keyboard
        <span className={className} role="note" aria-label={label} tabIndex={0} {...host}>
          {children}
        </span>
      )}
    </Tip>
  );
}
