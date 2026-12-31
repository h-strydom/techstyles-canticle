import type { ReactNode } from "react";
import "./meter.css";

/** How far one number reaches toward another, as a thin bar. It only shows, so its figures must stand elsewhere. */
export function Meter({ value, max, className }: { value: number; max: number; className: string }): ReactNode {
  return <progress className={`meter ${className}`} value={value} max={max} aria-hidden="true" />;
}
