import type { ReactNode } from "react";
import { InControl } from "./inside.ts";
import { Tip, type TipText } from "./tip.tsx";
import "./slot.css";

/** A slot is either changed by picking it, or it is fixed. The tooltip says why. */
export type SlotProps = ({ onPick: () => void; fixed?: never } | { fixed: true; onPick?: never }) & {
  height: "tall" | "short";
  /** Marks a slot whose content is not the one that it came with. */
  marked?: boolean;
  picture: ReactNode;
  tip: TipText;
  /** The lines of text beside the picture. A line that is too long ends in dots. */
  children: ReactNode;
};

export function Slot({ height, marked = false, picture, tip, onPick, fixed, children }: SlotProps): ReactNode {
  return (
    <Tip {...tip}>
      {(host) => (
        <button
          type="button"
          className={marked ? `slot ${height} marked` : `slot ${height}`}
          aria-disabled={fixed === true}
          onClick={onPick}
          {...host}
        >
          <InControl value>
            {picture}
            <span className="slot-text">{children}</span>
          </InControl>
        </button>
      )}
    </Tip>
  );
}
