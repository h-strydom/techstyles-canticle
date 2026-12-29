import type { ReactNode } from "react";

/** One part in the catalogue. The check `catalogue` looks for each part behind `part:`. */
export interface Entry {
  part: (props: never) => ReactNode;
  use: string;
  wide?: boolean;
  /** Each state of the part, under its name. */
  states: Record<string, ReactNode>;
}
