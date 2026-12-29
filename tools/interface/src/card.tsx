import type { ReactNode } from "react";
import { InControl } from "./inside.ts";
import { Tip } from "./tip.tsx";
import "./card.css";

export type CardTone = "plain" | "marked" | "dark" | "cool";

interface CardContent {
  /** Names the card for a screen reader. */
  label: string;
  tone?: CardTone;
  children: ReactNode;
}

/** A surface for one subject. */
export function Card({ label, tone = "plain", children }: CardContent): ReactNode {
  return (
    <section className={`card ${tone}`} aria-label={label}>
      {children}
    </section>
  );
}

/** A card that is picked as a whole, such as one of three. Its name is its text. */
export type PickCardProps = { tone?: CardTone; children: ReactNode } & (
  | { onPick: () => void; unavailable?: never }
  | { unavailable: string; onPick?: never }
);

export function PickCard({ tone = "plain", children, onPick, unavailable }: PickCardProps): ReactNode {
  return (
    <Tip title={unavailable}>
      {(host) => (
        <button
          type="button"
          className={`card pick ${tone}`}
          aria-disabled={unavailable !== undefined}
          onClick={onPick}
          {...host}
        >
          <InControl value>{children}</InControl>
        </button>
      )}
    </Tip>
  );
}
