/* A home page with one save, and calls that answer it, for the tests of what comes after it. */
import type { Door } from "../src/door.ts";
import { runDoor } from "./run-door.ts";
import type { Choice, CrownShop, Glory, Home, Offer, SaveLine, Shop, Upgrade } from "../src/values.ts";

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

function upgrade(name: string, more: Partial<Upgrade>): Upgrade {
  const same = { id: name, name, art: "food", level: 0, max: 5, now: "", after: "more", price: 10 };
  return {
    ...same,
    action: "Buy",
    lock: "",
    mastery: "A mastery",
    mastery_text: "What it gives",
    every: "1 · 2",
    spelled: [],
    ...more,
  };
}

export const GLORY: Glory = {
  upgrades: [
    upgrade("near", {}),
    upgrade("dear", { price: 999, lock: "Not enough Glory" }),
    upgrade("forever", { max: 0 }),
    ...Array.from({ length: 20 }, (_, at) => upgrade(`more ${at}`, {})),
  ],
  glory: 50,
  said: "",
};

type SaveCalls = Omit<
  Door,
  | (
      | "opened"
      | "screen"
      | "history"
      | "items"
      | "wear"
      | "improveItem"
      | "roll"
      | "back"
      | "difficulty"
      | "levels"
      | "recalculate"
      | "play"
      | "match"
      | "pretend"
      | "seen"
      | "drop"
      | "again"
      | "takeLoss"
    )
  | (
      | "yourCivs"
      | "chooseCiv"
      | "playAs"
      | "options"
      | "swap"
      | "setAge"
      | "setVersion"
      | "improve"
      | "twice"
      | "lostArt"
    )
>;

export const CROWNS: CrownShop = {
  tabs: [{ title: "Your civilisations", lines: ["civs"] }],
  upgrades: [
    {
      id: "civ_bonuses",
      tab: "civs",
      name: "Civ Bonuses",
      art: "store/town_center",
      level: 0,
      max: 3,
      now: "",
      after: "Swap 1 civ bonus",
      price: 3,
      action: "Buy",
      lock: "",
      every: ["Swap 1 civ bonus", "Swap 2 civ bonuses", "Swap 3 civ bonuses"],
      refund: 0,
      note: "",
    },
  ],
  crowns: 3,
  said: "",
};

export function saveCalls(): SaveCalls {
  const home = async (): Promise<Home> => HOME;
  const open = async (): Promise<Home> => ({ ...HOME, opened: true });
  return {
    run: runDoor(),
    home,
    civs: async () => CHOICE,
    store: async () => SHOP,
    unlock: async () => SHOP,
    gloryStore: async () => GLORY,
    buyUpgrade: async () => GLORY,
    crownShop: async () => CROWNS,
    buyCrown: async () => CROWNS,
    refund: async () => CROWNS,
    feats: async () => ({ feats: [], civs: [], achievements: [] }),
    claim: async () => ({ feats: [], civs: [], achievements: [] }),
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
