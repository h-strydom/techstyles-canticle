import type { Entry } from "interface/catalogue";
import { PIECES } from "./pieces.tsx";
import { WORDS } from "./words.tsx";

export const OWN: Record<string, Entry[]> = { "Words and figures": WORDS, "Pieces and maps": PIECES };
