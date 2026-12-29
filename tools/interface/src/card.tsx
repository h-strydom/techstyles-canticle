import type { ReactNode } from "react";
import "./card.css";

export type CardTone = "plain" | "next" | "boss" | "ally";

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

/** A card that is picked as a whole, such as one of three. */
export type PickCardProps = CardContent &
  ({ onPick: () => void; unavailable?: never } | { unavailable: true; onPick?: never });

export function PickCard({ label, tone = "plain", children, onPick, unavailable }: PickCardProps): ReactNode {
  return (
    <button
      type="button"
      className={`card pick ${tone}`}
      aria-label={label}
      aria-disabled={unavailable === true}
      onClick={onPick}
    >
      {children}
    </button>
  );
}
