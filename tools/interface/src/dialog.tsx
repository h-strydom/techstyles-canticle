import { type ReactNode, useCallback, useId } from "react";
import "./dialog.css";

/**
 * One question or one result, over the whole window. It is open for as long as it is rendered. Either Escape
 * closes it, or it must be answered with one of its actions.
 */
export type DialogProps = {
  title: string;
  wide?: boolean;
  children: ReactNode;
  actions: ReactNode;
} & ({ onClose: () => void; mustAnswer?: never } | { mustAnswer: true; onClose?: never });

export function Dialog({ title, wide = false, children, actions, onClose, mustAnswer }: DialogProps): ReactNode {
  const id = useId();
  // Closing before the element leaves the page gives the focus back to where it was.
  const open = useCallback((node: HTMLDialogElement) => {
    node.showModal();
    const enabled = 'button:not([aria-disabled="true"])';
    (node.querySelector<HTMLElement>(`${enabled}[data-first]`) ?? node.querySelector<HTMLElement>(enabled))?.focus();
    return () => node.close();
  }, []);
  return (
    <dialog
      className={wide ? "dialog wide" : "dialog"}
      aria-labelledby={id}
      ref={open}
      onCancel={(event) => {
        event.preventDefault();
        onClose?.();
      }}
      // A second Escape gets past `cancel` in a browser, so a question that must be answered stops the key.
      onKeyDown={(event) => {
        if (mustAnswer === true && event.key === "Escape") {
          event.preventDefault();
        }
      }}
    >
      <h2 id={id}>{title}</h2>
      {children}
      <div className="dialog-actions">{actions}</div>
    </dialog>
  );
}
