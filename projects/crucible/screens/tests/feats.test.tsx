// @vitest-environment happy-dom
/* The Feats page: its entry of the menu, and what it shows of what the core gives. */
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, test } from "vitest";
import { App } from "../src/app.tsx";
import type { Door } from "../src/door.ts";
import type { FeatCard, FeatsPage, GoalCard, Match, Screen } from "../src/values.ts";
import { button, press, until } from "./drive.ts";
import { saveCalls } from "./home.ts";

const card = (name: string, more: Partial<FeatCard> = {}): FeatCard => ({
  id: name,
  due: false,
  name,
  art: "",
  text: `${name} text`,
  have: 3,
  need: 10,
  reached: 1,
  levels: 4,
  sign: "glory",
  pays: 7,
  ...more,
});

const PAGE: FeatsPage = {
  feats: [card("Victor", { reached: 2 }), card("Streak", { reached: 4, pays: 0 })],
  civs: Array.from({ length: 30 }, (_, at) => card(`Civ ${at}`, { sign: "shard", reached: 0 })),
  achievements: [],
};

const goal = (name: string, tier: number, done = false, due = false): GoalCard => ({
  id: name,
  name,
  art: "",
  tier,
  text: `${name} text`,
  buff: "+1 thing",
  done,
  due,
});

const screen = (feats: boolean): Screen => ({
  sample: false,
  notice: "",
  difficulties: ["Easiest"],
  difficulty: 0,
  wins: { count: 0, of: 3, words: "3 more wins", tip: "tip", runs: 0, crucible: false },
  own: {
    name: "Britons",
    art: "britons",
    unit: "Longbowman",
    items: "",
    pieces: "Unchanged.",
    change: false,
    lock: "",
  },
  levels: {
    potential: 3,
    potential_max: 5,
    potential_tip: "Stronger enemies.",
    chaos: 0,
    chaos_max: 1,
    chaos_tip: "Less certain.",
  },
  recalculate: false,
  board: null,
  empty: "Nothing to roll",
  can_bring_back: false,
  menu: feats ? [{ id: "feats", new: false, waiting: 0 }] : [],
  fought: feats ? 1 : 0,
});

const NONE: Match = {
  state: "none",
  sample: false,
  title: "",
  lines: [],
  fallen: [],
  paid: [],
  wins: null,
  watch: false,
};

const never = (): Promise<never> => new Promise<never>(() => undefined);

function doorWith(feats: boolean): Door {
  const match = async (): Promise<Match> => NONE;
  const shown = async (): Promise<Screen> => screen(feats);
  return {
    ...saveCalls(),
    feats: async () => PAGE,
    claim: async () => PAGE,
    screen: shown,
    roll: shown,
    back: shown,
    difficulty: shown,
    levels: shown,
    recalculate: shown,
    opened: shown,
    play: match,
    match,
    pretend: match,
    seen: match,
    drop: match,
    again: match,
    takeLoss: match,
    history: never,
    items: never,
    wear: never,
    improveItem: never,
    yourCivs: never,
    playAs: never,
    chooseCiv: never,
    options: never,
    swap: never,
    twice: never,
    lostArt: never,
    setAge: never,
    setVersion: never,
    improve: never,
  };
}

let root: Root;
beforeEach(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  root = createRoot(document.body);
});
afterEach(async () => {
  await act(async () => root.unmount());
});

async function table(feats: boolean): Promise<void> {
  await act(async () => root.render(<App door={doorWith(feats)} />));
  await press(button("Continue"));
  await until(() => document.body.textContent.includes("Nothing to roll") || document.querySelector(".melee") !== null);
}

const entry = (): boolean =>
  [...document.querySelectorAll(".menu-entry")].some((each) => each.textContent.startsWith("Feats"));
const cards = (): string[] => [...document.querySelectorAll(".feat b")].map((each) => each.textContent);
const tabs = (): string[] => [...document.querySelectorAll('[role="tab"]')].map((each) => each.textContent);

test("there is no entry before the first battle", async () => {
  await table(false);
  expect(entry()).toBe(false);
});

test("a card shows its levels as blocks, and no pay after the last", async () => {
  await table(true);
  await press(button("Feats"));
  await until(() => cards().length > 0);
  const [victor, streak] = [...document.querySelectorAll(".feat")];
  expect(victor?.querySelectorAll(".block")).toHaveLength(4);
  expect(victor?.querySelectorAll(".block.filled")).toHaveLength(2);
  expect(victor?.querySelector(".feat-pay")?.textContent).toBe("7");
  expect(streak?.querySelector(".reward-glory")).toBeNull();
  expect(document.querySelector(".feat-total")?.textContent).toContain("6");
});

test("there are two tabs, and the civilisations go over pages", async () => {
  await table(true);
  await press(button("Feats"));
  await until(() => cards().length > 0);
  expect(tabs()).toHaveLength(2);
  await press([...document.querySelectorAll<HTMLButtonElement>('[role="tab"]')][1] ?? button("none"));
  expect(cards()).toHaveLength(24);
  await press(button("Next page"));
  expect(cards()).toHaveLength(6);
});

/** Open the page of the feats with these achievements. */
async function openFeats(achievements: FeatsPage["achievements"]): Promise<void> {
  const door = { ...doorWith(true), feats: async (): Promise<FeatsPage> => ({ ...PAGE, achievements }) };
  await act(async () => root.render(<App door={door} />));
  await press(button("Continue"));
  await until(entry);
  await press(button("Feats"));
  await until(() => cards().length > 0);
}

test("the achievements stand in four tiers, each in its own column", async () => {
  const achievements = [goal("Plain", 0, true), goal("Steep", 3), goal("Second", 0)];
  await openFeats(achievements);
  expect(tabs()).toHaveLength(3);
  await press(button("Achievements"));
  const places = [...document.querySelectorAll(".goals > li")].map(
    (each) => each.querySelector("b")?.textContent ?? "",
  );
  expect(places).toHaveLength(24);
  expect([places[0], places[3], places[4]]).toEqual(["Plain", "Steep", "Second"]);
  expect(document.querySelector(".feat-total")?.textContent).toBe("1 of 3 done");
});

test("a tier with seven achievements gives all tiers a seventh row", async () => {
  const achievements = Array.from({ length: 7 }, (_, at) => goal(`Hard ${at}`, 2));
  await openFeats(achievements);
  await press(button("Achievements"));
  const places = [...document.querySelectorAll(".goals > li")];
  expect(places).toHaveLength(28);
  expect(places.at(-2)?.textContent).toContain("Hard 6");
});

test("an achievement that was met is lit until a click accepts it", async () => {
  const claimed: string[] = [];
  const page = (due: boolean): FeatsPage => ({ ...PAGE, achievements: [goal("Met", 0, !due, due), goal("Plain", 0)] });
  const door = {
    ...doorWith(true),
    feats: async (): Promise<FeatsPage> => page(true),
    claim: async (one: string): Promise<FeatsPage> => {
      claimed.push(one);
      return page(false);
    },
  };
  await act(async () => root.render(<App door={door} />));
  await press(button("Continue"));
  await until(entry);
  await press(button("Feats"));
  await until(() => cards().length > 0);
  await press(
    [...document.querySelectorAll<HTMLButtonElement>("button")].find((each) =>
      each.textContent.startsWith("Achievements"),
    ) ?? button("none"),
  );
  expect(document.querySelectorAll(".goal-due")).toHaveLength(1);
  expect(document.querySelector(".goal-due .badge-call")?.textContent).toContain("To claim");
  await press(document.querySelector<HTMLButtonElement>(".goal-claim") ?? button("none"));
  await until(() => document.querySelector(".goal-due") === null);
  expect(claimed).toEqual(["Met"]);
  expect(document.querySelector(".goals .done")?.textContent).toContain("Done");
  expect(document.querySelector(".goals .done .badge")).toBeNull();
});

test("your civilisation on the table names what you wear", async () => {
  const worn = async (): Promise<Screen> => {
    const shown = screen(false);
    return { ...shown, own: { ...shown.own, items: "You wear: Boots of the Scout" } };
  };
  await act(async () => root.render(<App door={{ ...doorWith(false), screen: worn, opened: worn }} />));
  await press(button("Continue"));
  await until(() => document.querySelector(".place.mine") !== null);
  expect(document.querySelector(".place.mine")?.textContent).toContain("Boots of the Scout");
});

test("items that came since the last time are named, once, and answered", async () => {
  const came: Match = {
    ...NONE,
    state: "owed",
    title: "Your item has come",
    paid: [{ kind: "item", amount: 1, name: "Boots of the Scout" }],
  };
  let seen = 0;
  const door = {
    ...doorWith(false),
    match: async () => came,
    seen: async () => {
      seen += 1;
      return NONE;
    },
  };
  await act(async () => root.render(<App door={door} />));
  await press(button("Continue"));
  await until(() => document.querySelector("dialog") !== null);
  expect(document.querySelector("dialog")?.textContent).toContain("Boots of the Scout");
  await press([...document.querySelectorAll<HTMLElement>("dialog button")].at(-1) ?? document.body);
  expect(seen).toBe(1);
  expect(document.querySelector("dialog")).toBeNull();
});

test("a feat whose reward waits is lit, and one click takes it and tells the table", async () => {
  const due = { ...PAGE, feats: [card("Victor", { due: true }), card("Streak")] };
  const claimed: string[] = [];
  let asked = 0;
  const door = {
    ...doorWith(true),
    screen: async (): Promise<Screen> => {
      asked += 1;
      return { ...screen(true), menu: [{ id: "feats", new: false, waiting: 1 - claimed.length }] };
    },
    opened: async (): Promise<Screen> => ({ ...screen(true), menu: [{ id: "feats", new: false, waiting: 1 }] }),
    feats: async (): Promise<FeatsPage> => due,
    claim: async (feat: string): Promise<FeatsPage> => {
      claimed.push(feat);
      return PAGE;
    },
  };
  await act(async () => root.render(<App door={door} />));
  await press(button("Continue"));
  await until(() => document.querySelector(".menu-entry .badge") !== null);
  await press(
    [...document.querySelectorAll<HTMLButtonElement>(".menu-entry")].find((each) =>
      each.textContent.startsWith("Feats"),
    ) ?? button("none"),
  );
  await until(() => cards().length > 0);
  expect(document.querySelectorAll(".feat-due")).toHaveLength(1);
  const before = asked;
  await press(document.querySelector<HTMLButtonElement>(".feat-claim") ?? button("none"));
  await until(() => asked > before);
  expect(claimed).toEqual(["Victor"]);
  expect(document.querySelector(".feat-due")).toBeNull();
  expect(document.querySelector(".menu-entry .badge")).toBeNull();
});
