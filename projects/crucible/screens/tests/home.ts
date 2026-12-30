/* A home page with one save, and calls that answer it, for the tests of what comes after it. */
import type { Door } from "../src/door.ts";
import type { Home, SaveLine } from "../src/values.ts";

export const SAVE: SaveLine = {
  id: "a",
  name: "First",
  civ: "Britons",
  art: "britons",
  about: "Britons · 1 win",
  glory: 3,
  shards: 2,
  crowns: 1,
  problem: "",
  parting: "Britons, 1 win. It stays a while.",
};

export const HOME: Home = { sample: false, saves: [SAVE], last: "a", opened: false, added: false, said: "" };

type SaveCalls = Omit<
  Door,
  "screen" | "roll" | "back" | "difficulty" | "play" | "match" | "pretend" | "seen" | "drop" | "again" | "takeLoss"
>;

export function saveCalls(): SaveCalls {
  const home = async (): Promise<Home> => HOME;
  const open = async (): Promise<Home> => ({ ...HOME, opened: true });
  return {
    home,
    newGame: open,
    open,
    rename: home,
    delete: home,
    exportText: async () => ({ text: "CRUCIBLE2:abc", said: "" }),
    exportFile: home,
    importText: home,
    importFile: home,
    copy: async () => undefined,
    exit: async () => undefined,
  };
}
