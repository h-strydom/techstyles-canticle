/** Say what went wrong, for the player. */
export const worded = (error: unknown): string => (error instanceof Error ? error.message : String(error));
