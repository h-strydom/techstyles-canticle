// @vitest-environment happy-dom
/* The whole way, with the real core behind the page: roll, look, play, a made-up result, amounts, roll again. */
import { spawn } from "node:child_process";
import { act } from "react";
import { afterAll, beforeAll, expect, test, vi } from "vitest";
import { button, dialog, press, until } from "./drive.ts";

/* Real maps are made and checked here, about a second each, and more on a busy computer. These limits only end a
   test that hangs. */
vi.setConfig({ testTimeout: 60_000, hookTimeout: 60_000 });

const CALLS = [
  "home",
  "civs",
  "new_game",
  "screen",
  "opened",
  "history",
  "items",
  "wear",
  "improve_item",
  "roll",
  "back",
  "difficulty",
  "play",
  "match",
  "pretend",
  "seen",
  "replay",
  "drop",
  "again",
  "take_loss",
  "your_civs",
  "choose_civ",
  "play_as",
  "options",
  "swap",
  "set_age",
  "set_version",
  "set_version",
  "improve",
];
const POOL = "projects/crucible/tests/data/melee_pool.json";

const core = spawn("uv", ["run", "--no-sync", "python", "projects/crucible/tests/screen_core.py", POOL], {
  stdio: ["pipe", "pipe", "inherit"],
});
const waiting: ((line: string) => void)[] = [];
let read = "";
core.stdout.setEncoding("utf8");
core.stdout.on("data", (chunk) => {
  read += chunk;
  for (let end = read.indexOf("\n"); end >= 0; end = read.indexOf("\n")) {
    waiting.shift()?.(read.slice(0, end));
    read = read.slice(end + 1);
  }
});

function ask(call: string, given: unknown[]): Promise<unknown> {
  return new Promise((done) => {
    waiting.push((line) => done(JSON.parse(line)));
    core.stdin.write(`${JSON.stringify({ call, given })}\n`);
  });
}

/* The table and the side, without the line that says after half a second that a roll is on its way. */
const board = (): string =>
  [...document.querySelectorAll(".seat, .melee-map, .side-goal, .side-pay")].map((each) => each.textContent).join("");
/* What stands on the pay card, without its tooltips: a count of wins may stand in one, never a rate or an amount. */
function reward(): string {
  const card = document.querySelector('[aria-label="Reward"]');
  const tips = [...(card?.querySelectorAll('[role="tooltip"]') ?? [])];
  return tips.reduce((text, tip) => text.replace(tip.textContent, ""), card?.textContent ?? "");
}

async function changes(label: string): Promise<void> {
  const before = board();
  await press(button(label));
  await until(() => board() !== before);
}

async function play(outcome: string, title: string): Promise<string> {
  await press(button("Play this map"));
  await until(() => dialog() !== null);
  await press(button(outcome));
  await until(() => dialog()?.querySelector("h2")?.textContent === title);
  return dialog()?.textContent ?? "";
}

/* The next battle arrives after its dialog is gone. */
async function next(): Promise<void> {
  const before = board();
  await press(button("Next map"));
  await until(() => dialog() === null && board() !== before);
}

beforeAll(async () => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  const api = Object.fromEntries(CALLS.map((call) => [call, (...given: unknown[]) => ask(call, given)]));
  Object.assign(window, { pywebview: { api } });
  document.body.innerHTML = '<div id="root"></div>';
  await act(() => import("../src/main.tsx"));
  await until(() => document.querySelector(".heading") !== null);
  await press(button("New game"));
  await until(() => document.querySelector(".tiles") !== null);
  await press(button("Lock in"));
  await until(() => document.querySelector(".melee") !== null);
});

afterAll(() => core.stdin.end());

test("roll, look, and see the kinds of reward without a figure", async () => {
  expect(document.querySelectorAll(".seat")).toHaveLength(8);
  const menu = (): string => document.querySelector("nav.menu")?.textContent ?? "";
  expect(menu()).not.toContain("History"); // nothing is finished yet
  const rolled = [...document.querySelectorAll(".map-rolls .roll-sign")];
  expect(rolled.map((each) => each.getAttribute("aria-label"))).toContainEqual(
    expect.stringMatching(/gold \((Bronze|Silver|Gold)\)$/u),
  );
  expect(rolled.every((each) => each.querySelector("img") !== null)).toBe(true);
  expect(reward()).not.toBe("");
  expect(reward()).not.toMatch(/\d/);
  const map = (): string => document.querySelector(".melee-map")?.textContent ?? "";
  const first = map();
  await changes("Roll again");
  await changes("Last map");
  expect(map()).toBe(first);
  await changes("Higher");
});

test("play, win with exact amounts, and roll again", async () => {
  button("Play this map").focus();
  const said = await play("You won", "Victory");
  expect(said).toContain("For the win");
  expect(document.querySelectorAll(".payouts li").length).toBeGreaterThan(2);
  await next();
  expect(button("Play this map").getAttribute("aria-disabled")).toBe("false");
});

test("a lost battle pays for the fallen enemy, and giving up pays nothing", async () => {
  await play("You lost, one enemy had fallen", "Defeat");
  expect(document.querySelectorAll(".payouts li")).toHaveLength(1);
  await next();
  expect(await play("You gave up at once", "Defeat")).not.toBe("");
  expect(document.querySelector(".payouts")).toBeNull(); // nobody fell, so a sentence stands in its place
  expect(button("Try it again")).toBeDefined();
  await next();
});

test("a result starts on the next map, and can be played again as it was", async () => {
  const map = (): string => document.querySelector(".melee-map")?.textContent ?? "";
  const fought = map();
  await play("You won", "Victory");
  expect(document.activeElement).toBe(button("Next map"));
  await press(button("Play it again"));
  await until(() => dialog()?.querySelector("h2")?.textContent === "Waiting for the game");
  expect(map()).toBe(fought);
  await press(button("You won"));
  await until(() => dialog()?.querySelector("h2")?.textContent === "Victory");
  await next();
});

test("a match without a result leaves the battle on the table", async () => {
  const before = board();
  await play("No result", "No result");
  await press(button("Back to the table"));
  await until(() => dialog() === null);
  expect(board()).toBe(before);
});

test("a match that ended without a winner can be loaded again, or taken as a loss", async () => {
  /* The test before left such a match, and Play does not drop it: it asks again what becomes of it. */
  await press(button("Play this map"));
  await until(() => dialog()?.querySelector("h2")?.textContent === "No result");
  await press(button("Load it again"));
  await until(() => dialog()?.querySelector("h2")?.textContent !== "No result");
  await press(button("No result"));
  await until(() => dialog()?.querySelector("h2")?.textContent === "No result");
  await press(button("Take it as a loss"));
  await until(() => dialog()?.querySelector("h2")?.textContent === "Defeat");
  await next();
  expect(dialog()).toBeNull();
});

const tile = (name: string): HTMLElement =>
  document.querySelector(`.tile span[title="${name}"]`)?.closest("button") ?? button(name);

/* Your Civs with the real core: what arrives passes its checks, and only the unique unit's place is open. */
test("your civilisation's places open on the grid of all civilisations, and a shut one locks nothing in", async () => {
  await press(button("Your Civs"));
  await until(() => document.querySelector(".yc-row") !== null);
  expect(document.querySelectorAll(".yc-tile.unit, .yc-tile.tech")).not.toHaveLength(0);
  await press(document.querySelector<HTMLElement>(".yc-row") ?? document.body);
  await until(() => document.querySelector(".yc-pickinfo button") !== null);
  expect(document.querySelectorAll(".tile")).toHaveLength(56);
  await press(tile("Franks"));
  const lock = document.querySelector<HTMLElement>(".yc-pickinfo button");
  expect(lock?.getAttribute("aria-disabled")).toBe("true");
  expect(document.querySelectorAll(".yc-piece")).not.toHaveLength(0);
  await press(button("Back"));
  await press(document.querySelector<HTMLElement>(".yc-civbox") ?? document.body);
  await press(tile("Goths"));
  await press(button("Change the Goths"));
  await until(() => document.querySelector(".yc-civbox")?.textContent.includes("Goths") === true);
  // What is changed there does not become the civilisation that goes into battle.
  await press(button("Grand Melee"));
  await until(() => document.querySelector(".melee")?.textContent.includes("Your Britons") === true);
});

test("History lists the finished battles, and the table is where it was left", async () => {
  await press(button("History"));
  await until(() => document.querySelectorAll(".past").length > 0);
  expect(document.querySelectorAll(".past").length + document.querySelectorAll(".no-past").length).toBe(8);
  await press(button("Grand Melee"));
  expect(document.querySelector(".melee")).not.toBeNull();
});

test("Your Civs shows what the core says of the room: your own pieces are free, a borrowed one takes its cost", async () => {
  const said = (): string => document.querySelector(".yc-room-said")?.textContent ?? "";
  await press(button("Your Civs"));
  await until(() => document.querySelector(".yc-civbox") !== null);
  expect(said()).toMatch(/^0 of \d+ complexity$/u);
  expect([...document.querySelectorAll(".yc-cost")].every((each) => each.textContent === "free")).toBe(true);
  await press(document.querySelector<HTMLElement>(".yc-tile.unit") ?? document.body);
  await until(() => document.querySelector(".yc-pickinfo button") !== null);
  await press(tile("Franks"));
  const piece = document.querySelector<HTMLElement>(".yc-piece") ?? document.body;
  const cost = piece.querySelector(".yc-cost")?.textContent ?? "";
  expect(cost).toMatch(/^[1-9]\d*$/u);
  await press(piece);
  expect(document.querySelector(".yc-adds")).not.toBeNull();
  await press(document.querySelector<HTMLElement>(".yc-pickinfo button") ?? document.body);
  await until(() => document.querySelector(".yc-civbox") !== null);
  expect(said().startsWith(`${cost} of `)).toBe(true);
  expect(document.querySelectorAll(".yc-part")).toHaveLength(1);
});
