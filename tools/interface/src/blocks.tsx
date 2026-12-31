import type { ReactNode } from "react";
import "./blocks.css";

/** Levels as separate blocks, one for each, filled up to the one reached. A screen gives the filled their colour. */
export function Blocks({
  filled,
  total,
  label,
  className = "",
}: {
  filled: number;
  total: number;
  label: string;
  className?: string;
}): ReactNode {
  return (
    <span className={`blocks ${className}`}>
      <span className="blocks-said">{label}</span>
      {Array.from({ length: total }, (_, at) => (
        <i key={at} className={at < filled ? "block filled" : "block"} aria-hidden="true" />
      ))}
    </span>
  );
}
