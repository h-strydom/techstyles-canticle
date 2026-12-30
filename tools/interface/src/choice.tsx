import type { ReactNode } from "react";
import { InControl } from "./inside.ts";
import { Tip, type TipText } from "./tip.tsx";
import "./choice.css";

/** Something that is pressed as a whole, such as a tile, a row or a cell of a grid. The caller gives its look. */
export function Choice({
  look,
  label,
  tip,
  off = false,
  chosen,
  onPick,
  children,
}: {
  look: string;
  /** What a screen reader says for it, when its text does not say enough. */
  label?: string | undefined;
  tip?: TipText | undefined;
  /** It cannot be used. What it shows has to say why. */
  off?: boolean | undefined;
  /** It is the one of its group that is picked. */
  chosen?: boolean | undefined;
  onPick: () => void;
  children: ReactNode;
}): ReactNode {
  return (
    <Tip title={tip?.title} lines={tip?.lines ?? []}>
      {(host) => (
        <button
          type="button"
          className={`choice ${look}`}
          aria-label={label}
          aria-disabled={off}
          aria-pressed={chosen}
          onClick={off ? undefined : onPick}
          {...host}
        >
          <InControl value>{children}</InControl>
        </button>
      )}
    </Tip>
  );
}
