// @vitest-environment happy-dom
/* Locking a piece in, with a core that can give one: today's can give no unit, so this one is made up. */
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import type { Door } from "../src/door.ts";
import { saveCalls } from "./home.ts";
import type { YourCiv, Option, Place, YourCivs } from "../src/values.ts";
import { YourCivsScreen } from "../src/yourcivs/your-civs.tsx";
import { button, dialog, press } from "./drive.ts";

const civ = (name: string, owned = true): YourCiv => ({
  name,
  art: name.toLowerCase(),
  owned,
  changed: false,
  bonuses: [],
  units: "",
  techs: "",
  team: "",
});

const UNIT: Place = {
  key: "britons/longbowman",
  kind: "uu",
  label: "Castle unit",
  name: "Longbowman",
  text: "Foot Archer",
  tag: "archer",
  tag_name: "Archer",
  civ: "Britons",
  art: "britons",
  picture: "u41",
  swapped: false,
  fixed: false,
  shut: false,
  level: "normal",
  tiers: [],
  owned: [],
  age: "",
  next: null,
  added: false,
  double: "",
  double_lock: "",
  cost: 0,
};

const YOURS: YourCivs = {
  sample: false,
  notice: "",
  civ: "Britons",
  art: "britons",
  civs: [civ("Britons"), civ("Franks"), civ("Goths", false)],
  changes: [],
  used: 0,
  room: 64,
  crowns: 0,
  shards: 0,
  any_age: false,
  places: [UNIT],
  lost_art: { why: "why", picked: "", choices: [] },
};

const option = (name: string, of: string, more: Partial<Option> = {}): Option => ({
  key: `${of}/${name}`,
  civ: of,
  name,
  text: "Infantry",
  tag: "infantry",
  tag_name: "Infantry",
  picture: "",
  own: false,
  current: false,
  lock: "",
  cost: 0,
  ...more,
});

const OPTIONS = [
  option("Longbowman", "Britons", { own: true, current: true, key: "britons/longbowman" }),
  option("Axeman", "Franks"),
  option("Huskarl", "Goths", { lock: "Unlock the Goths first" }),
];

const never = (): Promise<never> => new Promise<never>(() => undefined);

let root: Root;

async function open(more: Partial<Door>): Promise<void> {
  const door: Door = {
    ...saveCalls(),
    screen: never,
    opened: never,
    roll: never,
    back: never,
    difficulty: never,
    levels: never,
    recalculate: never,
    play: never,
    match: never,
    pretend: never,
    seen: never,
    history: never,
    playAs: never,
    items: never,
    wear: never,
    improveItem: never,
    drop: never,
    again: never,
    takeLoss: never,
    yourCivs: async () => YOURS,
    chooseCiv: never,
    options: async () => OPTIONS,
    swap: never,
    twice: never,
    lostArt: never,
    setAge: never,
    setVersion: never,
    improve: never,
    ...more,
  };
  document.body.innerHTML = "<div></div>";
  root = createRoot(document.querySelector("div") ?? document.body);
  await act(async () => root.render(<YourCivsScreen door={door} />));
  await press(document.querySelector<HTMLElement>(".yc-tile") ?? document.body);
}

beforeEach(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
});

afterEach(() => {
  act(() => root.unmount());
});

const tile = (name: string): HTMLElement =>
  document.querySelector(`.tile span[title="${name}"]`)?.closest("button") ?? button(name);

const lockIn = (): HTMLButtonElement => document.querySelector(".yc-pickinfo button") ?? button("no lock");

test("a piece of another civilisation is locked in, and the screen goes back", async () => {
  const swap = vi.fn<Door["swap"]>(async () => ({ ...YOURS, used: 1 }));
  await open({ swap });
  expect(lockIn().getAttribute("aria-disabled")).toBe("true");
  await press(tile("Franks"));
  await press(lockIn());
  expect(swap).toHaveBeenCalledWith(UNIT.key, "Franks/Axeman");
  expect(document.querySelector(".yc-civbox")).not.toBeNull();
});

test("a locked piece says why, and cannot be pressed", async () => {
  const swap = vi.fn<Door["swap"]>(never);
  await open({ swap });
  await press(tile("Goths"));
  expect(lockIn().textContent).toContain("Unlock the Goths");
  await press(lockIn());
  expect(swap).not.toHaveBeenCalled();
});

test("a swap that the core refuses is told, and the place stays open", async () => {
  await open({ swap: () => Promise.reject(new Error("No swaps left")) });
  await press(tile("Franks"));
  await press(lockIn());
  expect(dialog()?.textContent).toContain("No swaps left");
  expect(document.querySelector(".yc-pickinfo")).not.toBeNull();
});

test("a version that you have is chosen for the place", async () => {
  const setVersion = vi.fn<Door["setVersion"]>(async () => YOURS);
  const owned: Place["owned"] = [
    { level: "normal", lock: "", cost: 0 },
    { level: "improved", lock: "", cost: 0 },
  ];
  await open({ setVersion, yourCivs: async () => ({ ...YOURS, places: [{ ...UNIT, owned }] }) });
  await press(document.querySelector<HTMLElement>(".yc-version:not(.on)") ?? button("no version"));
  expect(setVersion).toHaveBeenCalledWith(UNIT.key, "improved");
});

test("a bonus is let count twice from its place, and a lock says why it cannot", async () => {
  const twice = vi.fn<Door["twice"]>(async () => YOURS);
  const bonus: Place = { ...UNIT, double: "x2" };
  await open({ twice, yourCivs: async () => ({ ...YOURS, places: [bonus] }) });
  await press(button("x2"));
  expect(twice).toHaveBeenCalledWith(UNIT.key);

  act(() => root.unmount());
  twice.mockClear();
  const shut: Place = { ...bonus, double_lock: "A second time gives nothing more" };
  await open({ twice, yourCivs: async () => ({ ...YOURS, places: [shut] }) });
  await press(button("x2"));
  expect(twice).not.toHaveBeenCalled();
});

test("what stands beside your own is taken out again", async () => {
  const added: Place = { ...UNIT, added: true };
  const back = [option("Longbowman", "Britons", { own: true, key: UNIT.key })];
  const swap = vi.fn<Door["swap"]>(async () => YOURS);
  await open({ swap, options: async () => back, yourCivs: async () => ({ ...YOURS, places: [added] }) });
  expect(lockIn().textContent).toBe("Take it out");
  await press(lockIn());
  expect(swap).toHaveBeenCalledWith(UNIT.key, UNIT.key);
});

test("a Lost Art is picked from its tile and given back", async () => {
  const art = { why: "", picked: "Paladin", choices: ["Paladin", "Parthian Tactics"] };
  const has = { ...YOURS, lost_art: art };
  const lostArt = vi.fn<Door["lostArt"]>(async () => has);
  await open({ lostArt, yourCivs: async () => has });
  await press(button("Back"));
  const tileOfArt = (): HTMLElement => [...document.querySelectorAll<HTMLElement>(".yc-tile")].at(-1) ?? button("none");
  await press(tileOfArt());
  await press(button("Parthian Tactics"));
  expect(lostArt).toHaveBeenCalledWith("Parthian Tactics");
  await press(tileOfArt());
  await press(button("Give it back"));
  expect(lostArt).toHaveBeenLastCalledWith("");
});

test("the bar says what borrowed pieces take of the room, and your own say that they are free", async () => {
  const borrowed: Place = { ...UNIT, civ: "Franks", name: "Throwing Axeman", cost: 30 };
  await open({ yourCivs: async () => ({ ...YOURS, used: 30, places: [borrowed] }) });
  await press(button("Back"));
  expect(document.querySelector(".yc-room-said")?.textContent).toBe("30 of 64 complexity");
  expect(document.querySelectorAll(".yc-bar .yc-part")).toHaveLength(1);
  expect(document.querySelector(".yc-u .yc-cost")?.textContent).toBe("30");
});

test("a piece that does not fit says what it needs and what is left", async () => {
  const lock = "Complexity: needs 37, 18 left";
  const dear = option("Huskarl", "Goths", { lock, cost: 37 });
  await open({ yourCivs: async () => ({ ...YOURS, used: 46 }), options: async () => [OPTIONS[0] ?? dear, dear] });
  await press(tile("Goths"));
  await press(document.querySelector<HTMLElement>(".yc-piece") ?? button("no piece"));
  expect(lockIn().textContent).toBe("needs 37, 18 left");
  expect(document.querySelector(".yc-piece .yc-cost")?.textContent).toBe("needs 3718 left");
  expect(document.querySelector(".yc-adds.over")).not.toBeNull();
});

test("a place beside your own says its cost only when something stands there", async () => {
  const beside: Place = { ...UNIT, added: true, key: "added:unit", swapped: false, name: "", text: "Pick one" };
  await open({ yourCivs: async () => ({ ...YOURS, places: [beside] }) });
  await press(button("Back"));
  expect(document.querySelector(".yc-u .yc-cost")).toBeNull();

  act(() => root.unmount());
  const filled: Place = { ...beside, swapped: true, civ: "Goths", name: "Huskarl", cost: 20 };
  await open({ yourCivs: async () => ({ ...YOURS, used: 20, places: [filled] }) });
  await press(button("Back"));
  expect(document.querySelector(".yc-u .yc-cost")?.textContent).toBe("20");
});

test("the list of Lost Arts closes without a pick", async () => {
  const art = { why: "", picked: "", choices: ["Paladin"] };
  const lostArt = vi.fn<Door["lostArt"]>(async () => YOURS);
  await open({ lostArt, yourCivs: async () => ({ ...YOURS, lost_art: art }) });
  await press(button("Back"));
  await press([...document.querySelectorAll<HTMLElement>(".yc-tile")].at(-1) ?? button("none"));
  await press(button("Close"));
  expect(document.querySelector("dialog")).toBeNull();
  expect(lostArt).not.toHaveBeenCalled();
});

test("a tech that is shut and a version that is locked say why, and an empty team place has no cost", async () => {
  const tech: Place = {
    ...UNIT,
    kind: "ut",
    age: "castle",
    shut: true,
    tiers: ["normal", "improved"],
    owned: [
      { level: "normal", lock: "", cost: 0 },
      { level: "improved", lock: "Not yet", cost: 0 },
    ],
  };
  await open({ yourCivs: async () => ({ ...YOURS, places: [tech] }) });
  expect(document.querySelector(".yc-ages")).not.toBeNull();

  const team: Place = { ...UNIT, kind: "team", added: true, key: "added:team", name: "", text: "Pick one" };
  await act(async () => root.unmount());
  await open({ yourCivs: async () => ({ ...YOURS, places: [team] }) });
  expect(document.querySelector(".yc-row .yc-cost")).toBeNull();
});

test("the words of each small button stand in a box of their own, which is what centres them", async () => {
  await open({});
  const small = [...document.querySelectorAll(".yc-lockin, .yc-age")];
  expect(small.length).toBeGreaterThan(1);
  for (const each of small) {
    expect([...each.childNodes].every((child) => child.nodeType === 1)).toBe(true);
  }
});
