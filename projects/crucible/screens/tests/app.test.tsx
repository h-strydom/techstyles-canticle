// @vitest-environment happy-dom
/* What the screens do with answers that the real core gives seldom: slow, failing, refused, late. */
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "../src/app.tsx";
import { type Door, openDoor } from "../src/door.ts";
import type { Board, Match, Modifier, Screen } from "../src/values.ts";
import { saveCalls } from "./home.ts";
import { button, dialog, press } from "./drive.ts";

const noItems = async () => ({ tabs: [], cards: [], slots: [] });
const curse = (name: string): Modifier => ({ name, text: `${name} text`, medal: 0 });

const BOARD: Board = {
  number: 1,
  map: "Nowhere",
  map_art: "nowhere",
  signs: [{ art: "gold", words: "High gold", arrow: "up", row: "resources", medal: 0 }],
  goal: { name: "Conquest", text: "Defeat every enemy", line: "Conquest: 2v2, 160%" },
  globals: [curse("Dear"), curse("Cheap")],
  boons: [curse("Head start")],
  seats: [
    { civ: "Britons", art: "britons", ally: true, curses: [] },
    {
      civ: "Franks",
      art: "franks",
      ally: false,
      curses: [curse("One"), curse("Two"), curse("Three"), curse("Four")],
    },
    { civ: "Goths", art: "goths", ally: false, curses: [] },
  ],
  reward: {
    title: "Each pays",
    shares: [{ kind: "glory", name: "Glory", weight: 1, tip: "" }],
    odds: "Glory",
    win: "Two more",
  },
};

const SCREEN: Screen = {
  sample: false,
  notice: "",
  difficulties: ["Easiest", "Hard"],
  difficulty: 0,
  wins: { count: 1, of: 3, words: "2 more wins", tip: "tip", runs: 2, crucible: false },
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
  board: BOARD,
  empty: "",
  can_bring_back: false,
  menu: [],
  fought: 0,
};

const match = (state: Match["state"], more: Partial<Match> = {}): Match => ({
  state,
  sample: false,
  title: state,
  lines: [],
  fallen: [],
  paid: [],
  wins: null,
  watch: false,
  ...more,
});

const out = (state: Match["state"], more: Partial<Match> = {}): Match => match(state, { watch: true, ...more });
const title = (): string | undefined => dialog()?.querySelector("h2")?.textContent ?? undefined;
const seen = async (): Promise<Match> => match("none");

const never = (): Promise<never> => new Promise<never>(() => undefined);

function fake(more: Partial<Door> = {}): Door {
  const screen = async (): Promise<Screen> => SCREEN;
  const none = async (): Promise<Match> => match("none");
  const calls = { screen, roll: screen, back: screen, difficulty: screen, levels: screen, recalculate: screen };
  return {
    ...saveCalls(),
    history: async () => ({ won: "0 of 0 won", kept: "", battles: [], statistics: [] }),
    items: noItems,
    wear: noItems,
    improveItem: noItems,
    ...calls,
    play: none,
    match: none,
    pretend: none,
    seen: none,
    drop: none,
    again: none,
    opened: screen,
    takeLoss: none,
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
    ...more,
  };
}

let root: Root;

async function open(door: Door): Promise<string> {
  document.body.innerHTML = "<div></div>";
  root = createRoot(document.querySelector("div") ?? document.body);
  await act(async () => root.render(<App door={door} />));
  await press(button("Continue"));
  return document.body.textContent;
}

const wait = (time: number): Promise<unknown> => act(() => vi.advanceTimersByTimeAsync(time));

beforeEach(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  vi.useFakeTimers();
});

afterEach(() => {
  act(() => root.unmount());
  vi.useRealTimers();
});

test("a full table names each of a seat's curses, shown or counted", async () => {
  const page = await open(fake());
  for (const name of ["One", "Two", "Three", "Four", "Head start", "Dear", "Cheap", "Your ally", "No curse"]) {
    expect(page).toContain(name);
  }
  expect(document.querySelectorAll(".modifier.kind-curse")).toHaveLength(2);
});

test("an answer is only told to be on its way after half a second", async () => {
  const roll = vi.fn<Door["roll"]>(() => new Promise<Screen>((done) => setTimeout(() => done(SCREEN), 1200)));
  await open(fake({ roll }));
  await press(button("Roll again"));
  await press(button("Roll again"));
  const busy = (): string => document.querySelector(".melee-busy")?.textContent ?? "";
  await wait(400);
  expect(busy()).toBe("");
  await wait(200);
  expect(busy()).not.toBe("");
  await wait(700);
  expect(busy()).toBe("");
  expect(roll).toHaveBeenCalledTimes(1);
});

test("before the first battle arrives, a slow start says that it is rolling", async () => {
  await open(fake({ screen: () => new Promise<Screen>(() => undefined) }));
  await wait(600);
  expect(document.querySelector("output.waiting-first")?.textContent).not.toBe("");
});

test("without a battle the screen says why, and nothing can be played or rolled", async () => {
  const empty = { ...SCREEN, board: null, empty: "Nobody to fight.", sample: true };
  const page = await open(fake({ screen: async () => empty }));
  expect(page).toContain("Nobody to fight.");
  for (const label of ["Play this map", "Roll again", "Last map"]) {
    expect(button(label).getAttribute("aria-disabled")).toBe("true");
  }
});

test("a call that fails is told, and so is what the core has to say", async () => {
  await open(fake({ roll: () => Promise.reject(new Error("The core is gone.")) }));
  await press(button("Roll again"));
  expect(dialog()?.textContent).toContain("The core is gone.");
  await press(button("Close"));
  expect(dialog()).toBeNull();
});

test("a result that arrives after the dialog was closed is not missed", async () => {
  const answers = [out("playing"), match("won", { paid: [{ kind: "item", amount: 1, name: "An item" }] })];
  const later = vi.fn<Door["match"]>(async () => answers.shift() ?? match("none"));
  await open(fake({ play: async () => out("waiting"), match: later }));
  await press(button("Play this map"));
  await press(button("Back to the table"));
  expect(dialog()).toBeNull();
  await wait(5000);
  await wait(5000);
  expect(dialog()?.textContent).toContain("item");
  await press(button("Next map"));
  expect(dialog()).toBeNull();
});

test("a question that fails is asked again", async () => {
  const later = vi.fn<Door["match"]>(async () => match("lost"));
  later.mockResolvedValueOnce(match("none")).mockRejectedValueOnce(new Error("busy"));
  await open(fake({ play: async () => out("waiting"), match: later }));
  await press(button("Play this map"));
  await wait(5000);
  await wait(5000);
  expect(dialog()?.querySelector("h2")?.textContent).toBe("lost");
});

test("a battle that cannot be played says so in a sentence", async () => {
  await open(fake({ play: async () => match("refused", { lines: ["Not this one."] }) }));
  await press(button("Play this map"));
  expect(dialog()?.textContent).toContain("Not this one.");
});

test("an answer of another form is not taken", async () => {
  vi.useRealTimers();
  Object.assign(window, { pywebview: { api: { home: 1, screen: async () => ({ board: 3 }) } } });
  await expect(openDoor().screen()).rejects.toThrow("screen");
  await expect(openDoor().roll()).rejects.toThrow("roll");
});

test("the screens wait until the window offers its calls", async () => {
  Object.assign(window, { pywebview: undefined });
  const asked = openDoor().match();
  await wait(10);
  Object.assign(window, { pywebview: { api: { home: 1, match: async () => match("none") } } });
  window.dispatchEvent(new Event("pywebviewready"));
  await expect(asked).resolves.toEqual(match("none"));
});
test.each([["refused"], ["void"]] as const)(
  "a running battle is watched until its result, also after %s",
  async (other) => {
    const replies = [out("playing"), out(other)];
    let result = false;
    const later = async (): Promise<Match> => (result ? match("won") : out("playing"));
    await open(fake({ play: async () => replies.shift() ?? out("playing"), match: later, seen }));
    await press(button("Play this map"));
    await press(button("Back to the table"));
    await press(button("Play this map"));
    await press(button("Back to the table"));
    result = true;
    await wait(5000);
    await wait(5000);
    expect(title()).toBe("won");
  },
);

test("a battle of an earlier start is shown when the app opens", async () => {
  await open(fake({ match: async () => match("won"), seen }));
  await wait(10);
  expect(title()).toBe("won");
});

test("a notice is shown once", async () => {
  const noted = async (): Promise<Screen> => ({ ...SCREEN, notice: "The save is damaged." });
  await open(fake({ screen: noted, roll: noted }));
  await press(button("Close"));
  await press(button("Roll again"));
  expect(dialog()).toBeNull();
});

test("after some questions without an answer the dialog says so, and goes on asking", async () => {
  let gone = false;
  const later = async (): Promise<Match> => {
    if (gone) {
      throw new Error("The core is gone.");
    }
    return out("playing");
  };
  await open(fake({ play: async () => out("waiting"), match: later }));
  gone = true;
  await press(button("Play this map"));
  for (let asked = 0; asked < 5; asked += 1) {
    await wait(5000);
  }
  expect(dialog()?.textContent).toContain("The core is gone.");
  gone = false;
  await wait(5000);
  await wait(5000);
  expect(dialog()?.textContent).not.toContain("The core is gone.");
});

test("a battle that the game will never finish can be given up", async () => {
  const drop = vi.fn<Door["drop"]>(async () => match("none"));
  await open(fake({ play: async () => out("playing"), drop }));
  await press(button("Play this map"));
  await press(button("Give up on this battle"));
  expect(dialog()).toBeNull();
  expect(drop).toHaveBeenCalledTimes(1);
});

const entries = (): string[] => [...document.querySelectorAll("nav .menu-label")].map((each) => each.textContent);

test("the menu of a new save has the table and the saves alone", async () => {
  await open(fake());
  expect(entries()).toEqual(["Grand Melee", "Saves"]);
});

test("an entry that the save has is marked until it is opened", async () => {
  const menu = [
    { id: "your_civs", new: false, waiting: 0 },
    { id: "store", new: true, waiting: 0 },
    { id: "glory", new: true, waiting: 0 },
  ];
  const screen = async (): Promise<Screen> => ({ ...SCREEN, menu });
  const opened = vi.fn<Door["opened"]>(screen);
  await open(fake({ screen, opened }));
  expect(entries()).toEqual(["Grand Melee", "Your Civs", "Store", "Saves"]);
  expect(document.querySelectorAll("nav .badge")).toHaveLength(1);
  await press(button("Store"));
  expect(entries()).toEqual(["Glory Store", "Back"]);
  expect(opened).toHaveBeenCalledWith("store", "glory");
});

test("three curses fit a place, and only more than that are counted", async () => {
  const seats = [{ civ: "Franks", art: "franks", ally: false, curses: [curse("One"), curse("Two"), curse("Three")] }];
  await open(fake({ screen: async () => ({ ...SCREEN, board: { ...BOARD, seats } }) }));
  expect(document.querySelectorAll(".modifier.kind-curse")).toHaveLength(3);
  expect(document.querySelector(".place-more")).toBeNull();
});

test("an open History page is read again when a result arrived, also on the same battle of the table", async () => {
  let fought = 1;
  const history = vi.fn<Door["history"]>(async () => ({ won: "", kept: "", battles: [], statistics: [] }));
  const later = async (): Promise<Match> => (fought > 1 ? match("won") : out("playing"));
  const menu = [{ id: "history", new: false, waiting: 0 }];
  const screen = async (): Promise<Screen> => ({ ...SCREEN, fought, menu });
  await open(fake({ screen, history, play: async () => out("waiting"), match: later, seen }));
  await press(button("Play this map"));
  await press(button("Back to the table"));
  await press(button("History"));
  expect(history).toHaveBeenCalledTimes(1);
  fought = 2;
  await wait(5000);
  await wait(5000);
  await press(button("Next map"));
  expect(history).toHaveBeenCalledTimes(2);
});

test("play cannot be pressed again while the battle is written, and the words say so", async () => {
  const play = vi.fn<Door["play"]>(never);
  await open(fake({ play }));
  await press(button("Play this map"));
  await press(button("Play this map"));
  await wait(5000);
  expect(play).toHaveBeenCalledTimes(1);
  expect(button("Play this map").getAttribute("aria-disabled")).toBe("true");
  expect(document.querySelector(".melee-busy")?.textContent).toContain("Writing");
});

test("another of your civilisations is picked on the grid, and the table comes back with it", async () => {
  const one = { art: "", owned: true, changed: false, bonuses: [], units: "", techs: "", team: "" };
  const civs = [
    { ...one, name: "Britons" },
    { ...one, name: "Goths" },
  ];
  const nothing = { sample: false, notice: "", art: "", changes: [], used: 0, room: 64, crowns: 0, shards: 0 };
  const yourCivs = async () => ({
    ...nothing,
    civ: "Britons",
    civs,
    any_age: false,
    places: [],
    lost_art: { why: "", picked: "", choices: [] },
  });
  const mine = { ...SCREEN.own, change: true };
  const playAs = vi.fn<Door["playAs"]>(async () => ({ ...SCREEN, own: { ...mine, name: "Goths" } }));
  const screen = async (): Promise<Screen> => ({ ...SCREEN, own: mine });
  await open(fake({ screen, yourCivs, playAs }));
  await press(button("Change your civilisation"));
  const goths = document.querySelector<HTMLElement>('.tile span[title="Goths"]')?.closest("button");
  await press(goths ?? button("Goths"));
  await press(button("Play the Goths"));
  expect(playAs).toHaveBeenCalledWith("Goths");
  expect(document.querySelector(".melee")).not.toBeNull();
});

test("back at the table, what was changed on another page is read", async () => {
  const screen = vi.fn<Door["screen"]>(async () => ({
    ...SCREEN,
    menu: [{ id: "items", new: false, waiting: 0 }],
    fought: 1,
  }));
  await open(fake({ screen }));
  await press(button("Items"));
  const before = screen.mock.calls.length;
  await press(button("Grand Melee"));
  expect(screen.mock.calls.length).toBeGreaterThan(before);
});

test("The Crucible is in the menu once a run has opened", async () => {
  expect(await open(fake())).not.toContain("The Crucible");
  const wins = { count: 0, of: 3, words: "3 more", tip: "tip", runs: 0, crucible: true };
  await open(fake({ screen: async () => ({ ...SCREEN, wins }) }));
  await press(button("The Crucible"));
  await wait(10);
  expect(document.body.textContent).toContain("Start the run");
});

test.each([
  [1, "1 run waiting"],
  [2, "2 runs waiting"],
])("%i waiting runs are counted in words that fit", async (runs, words) => {
  const wins = { count: 0, of: 3, words: "3 more", tip: "tip", runs, crucible: true };
  expect(await open(fake({ screen: async () => ({ ...SCREEN, wins }) }))).toContain(words);
});

test("Potential and Chaos are set beside the table, each up to what is open", async () => {
  const levels = vi.fn<Door["levels"]>(async (potential, chaos) => ({
    ...SCREEN,
    levels: { ...SCREEN.levels, potential, chaos },
  }));
  await open(fake({ levels }));
  const step = async (label: string, last: boolean): Promise<void> => {
    const all = document.querySelectorAll<HTMLButtonElement>(`[aria-label="${label}"] button`);
    await press(all[last ? all.length - 1 : 0] ?? button("none"));
  };
  await step("Potential", true);
  expect(levels).toHaveBeenLastCalledWith(4, 0);
  await step("Chaos", true);
  expect(levels).toHaveBeenLastCalledWith(4, 1);
  await step("Chaos", true);
  expect(levels).toHaveBeenCalledTimes(2);
});

test.each([
  ["Recalculate", "yes"],
  ["Keep it as it is", "no"],
])("a new version asks to recalculate, and %s answers it", async (label, answer) => {
  const recalculate = vi.fn<Door["recalculate"]>(async () => SCREEN);
  await open(fake({ screen: async () => ({ ...SCREEN, recalculate: true }), recalculate }));
  expect(dialog()?.textContent).toContain("Recalculate this save?");
  await press(button(label));
  expect(recalculate).toHaveBeenCalledWith(answer);
  expect(dialog()).toBeNull();
});
