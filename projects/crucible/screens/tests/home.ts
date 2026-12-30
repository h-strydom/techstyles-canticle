/* A home page with one save, and calls that answer it, for the tests of what comes after it. */
import type { Door } from "../src/door.ts";
import type { Choice, Home, Offer, SaveLine, Shop } from "../src/values.ts";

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

export const CHOICE: Choice = {
  civs: [
    {
      name: "Britons",
      art: "britons",
      about: "Archer",
      topics: [{ title: "Bonuses", lines: ["Shepherds are quick"] }],
    },
    {
      name: "Nobodies",
      art: "nobodies",
      about: "Nothing",
      topics: [{ title: "Team bonus", lines: ["Nothing at all"] }],
    },
  ],
  first: "Britons",
};

function offer(name: string, more: Partial<Offer>): Offer {
  const card = { name, art: name, about: "A kind", topics: [] };
  return { card, region: "Nowhere", owned: false, own: 0, regional: 0, toward: 0, ready: false, ...more };
}

export const SHOP: Shop = {
  offers: [
    offer("Mine", { owned: true, toward: 15 }),
    offer("Near", { own: 13, regional: 2, toward: 15, ready: true }),
    offer("Far", { own: 1, toward: 1 }),
  ],
  cost: 15,
  owned: 1,
  first: "Near",
  said: "",
};

type SaveCalls = Omit<
  Door,
  | ("screen" | "roll" | "back" | "difficulty" | "play" | "match" | "pretend" | "seen" | "drop" | "again" | "takeLoss")
  | ("yourCivs" | "chooseCiv" | "options" | "swap" | "setAge" | "improve")
>;

export function saveCalls(): SaveCalls {
  const home = async (): Promise<Home> => HOME;
  const open = async (): Promise<Home> => ({ ...HOME, opened: true });
  return {
    home,
    civs: async () => CHOICE,
    store: async () => SHOP,
    unlock: async () => SHOP,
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
