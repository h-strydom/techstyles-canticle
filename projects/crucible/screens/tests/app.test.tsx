// @vitest-environment happy-dom
/* What the screens do with answers that the real core gives seldom: slow, failing, refused, late. */
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "../src/app.tsx";
import { type Door, openDoor } from "../src/door.ts";
import type { Board, Match, Modifier, Screen } from "../src/values.ts";
import { button, dialog, press } from "./drive.ts";

const curse = (name: string, much: Modifier["much"] = "plainly"): Modifier => ({
  name,
  text: `${name} text`,
  much,
  lowers: false,
});

const BOARD: Board = {
  number: 1,
  map: "Nowhere",
  map_art: "nowhere",
  dials: ["Ponds"],
  goal: { name: "Conquer", text: "Defeat every enemy", art: "nothing" },
  side: "You have an ally",
  globals: [curse("Dear", "a lot"), { ...curse("Cheap", ""), lowers: true }],
  boons: [curse("Head start", "")],
  seats: [
    { civ: "Britons", art: "britons", ally: true, curses: [] },
    { civ: "Franks", art: "franks", ally: false, curses: [curse("One"), curse("Two", ""), curse("Three")] },
    { civ: "Goths", art: "goths", ally: false, curses: [] },
  ],
  reward: { share: 0.5, raised: "up", lowered: "down", about: [], kinds: ["glory"], loss: "A little." },
};

const SCREEN: Screen = {
  sample: false,
  notice: "",
  difficulties: ["Easiest", "Hard"],
  difficulty: 0,
  wins: { count: 1, of: 3, words: "2 more wins", tip: "tip", runs: 2 },
  own: { name: "Britons", art: "britons", items: "No items.", pieces: "Unchanged." },
  board: BOARD,
  empty: "",
  can_bring_back: false,
};

const match = (state: Match["state"], more: Partial<Match> = {}): Match => ({
  state,
  sample: false,
  title: state,
  lines: [],
  paid: [],
  wins: null,
  ...more,
});

function fake(more: Partial<Door> = {}): Door {
  const screen = async (): Promise<Screen> => SCREEN;
  const none = async (): Promise<Match> => match("none");
  return { screen, roll: screen, back: screen, difficulty: screen, play: none, match: none, pretend: none, ...more };
}

let root: Root;

async function open(door: Door): Promise<string> {
  document.body.innerHTML = "<div></div>";
  root = createRoot(document.querySelector("div") ?? document.body);
  await act(async () => root.render(<App door={door} />));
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
  for (const name of ["One", "Two", "Three", "Head start", "Dear", "Cheap", "Your ally", "No curse"]) {
    expect(page).toContain(name);
  }
  expect(document.querySelectorAll(".seat-curses .modifier")).toHaveLength(1);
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
  const answers = [match("playing"), match("won", { paid: [{ kind: "item", amount: 1, of: "" }] })];
  const later = vi.fn<Door["match"]>(async () => answers.shift() ?? match("none"));
  await open(fake({ play: async () => match("waiting"), match: later }));
  await press(button("Play this map"));
  await press(button("Back to the table"));
  expect(dialog()).toBeNull();
  await wait(1000);
  await wait(1000);
  expect(dialog()?.textContent).toContain("item");
  await press(button("Roll the next map"));
  expect(dialog()).toBeNull();
});

test("a question that fails is asked again", async () => {
  const later = vi.fn<Door["match"]>().mockRejectedValueOnce(new Error("busy")).mockResolvedValue(match("lost"));
  await open(fake({ play: async () => match("waiting"), match: later }));
  await press(button("Play this map"));
  await wait(1000);
  await wait(1000);
  expect(dialog()?.querySelector("h2")?.textContent).toBe("lost");
});

test("a battle that cannot be played says so in a sentence", async () => {
  await open(fake({ play: async () => match("refused", { lines: ["Not this one."] }) }));
  await press(button("Play this map"));
  expect(dialog()?.textContent).toContain("Not this one.");
});

test("an answer of another form is not taken", async () => {
  vi.useRealTimers();
  Object.assign(window, { pywebview: { api: { screen: async () => ({ board: 3 }) } } });
  await expect(openDoor().screen()).rejects.toThrow("screen");
  await expect(openDoor().roll()).rejects.toThrow("roll");
});

test("the screens wait until the window offers its calls", async () => {
  Object.assign(window, { pywebview: undefined });
  const asked = openDoor().match();
  await wait(10);
  Object.assign(window, { pywebview: { api: { screen: 1, match: async () => match("none") } } });
  window.dispatchEvent(new Event("pywebviewready"));
  await expect(asked).resolves.toEqual(match("none"));
});
