// @vitest-environment happy-dom
/* Items: tabs only for what was found, and what the two buttons ask of the core. */
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, expect, test, vi } from "vitest";
import { Items, type ItemsDoor } from "../src/items/items.tsx";
import type { ItemCard, ItemsPage } from "../src/values.ts";
import { button, press } from "./drive.ts";

const card = (id: string, rarity: string): ItemCard => ({
  id,
  name: `${id} name`,
  group: "army",
  rarity,
  word: rarity || "Not found yet",
  type: "Archers",
  main: `${id} gives`,
  costs: "",
  lines: [],
  next: rarity === "" ? "" : "As Rare: 9%",
  price: 8,
  affordable: false,
  wearable: rarity !== "",
  worn: false,
});

const PAGE: ItemsPage = {
  tabs: [{ id: "army", name: "Army" }],
  cards: [card("boots", "magic"), card("axe", "")],
  slots: [""],
};

let root: Root | null = null;

async function open(door: ItemsDoor): Promise<void> {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  document.body.innerHTML = '<div id="root"></div>';
  const made = createRoot(document.getElementById("root") ?? document.body);
  root = made;
  await act(async () => made.render(<Items door={door} />));
}

afterEach(() => act(() => root?.unmount()));

const unavailable = (label: string): boolean => button(label).getAttribute("aria-disabled") === "true";

test("a found item can be put on, and one that was not found cannot", async () => {
  const wear = vi.fn<ItemsDoor["wear"]>(async () => PAGE);
  await open({ items: async () => PAGE, wear, improveItem: async () => PAGE });
  expect(document.querySelectorAll('[role="tab"]')).toHaveLength(1);
  expect(document.querySelectorAll(".ware, .no-ware")).toHaveLength(18);
  expect(unavailable("Improve")).toBe(true); // too few Shards
  await press(button("Put on"));
  expect(wear).toHaveBeenCalledWith("boots");
  await press(button("axe name"));
  expect(unavailable("Put on")).toBe(true);
});

test("after the last improvement the focus is on the button that stays", async () => {
  const boots = { ...card("boots", "epic"), affordable: true };
  const after = { ...PAGE, cards: [{ ...boots, rarity: "legendary", word: "Legendary", next: "" }] };
  await open({
    items: async () => ({ ...PAGE, cards: [boots] }),
    wear: async () => after,
    improveItem: async () => after,
  });
  button("Improve").focus();
  await press(button("Improve"));
  expect(document.activeElement).toBe(button("Put on"));
});

test("a worn item says what it costs and gives besides, and can be taken off", async () => {
  const worn = { ...card("boots", "epic"), worn: true, costs: "Less armour", lines: ["And speed"], type: "" };
  const horse = { ...card("saddle", "magic"), group: "horse" };
  const tabs = [...PAGE.tabs, { id: "horse", name: "Horse" }];
  const wear = vi.fn<ItemsDoor["wear"]>(async () => PAGE);
  const items = async (): Promise<ItemsPage> => ({ tabs, cards: [worn, horse], slots: ["boots"] });
  await open({ items, wear, improveItem: async () => PAGE });
  expect(document.body.textContent).toContain("Less armour");
  expect(document.body.textContent).toContain("And speed");
  await press(button("Take off"));
  expect(wear).toHaveBeenCalledWith("boots");
});

test("another kind of item opens on its tab, and an error from the program is shown", async () => {
  const horse = { ...card("saddle", "magic"), group: "horse" };
  const tabs = [...PAGE.tabs, { id: "horse", name: "Horse" }];
  const wear = async (): Promise<ItemsPage> => {
    throw new Error("Your save could not be written");
  };
  const items = async (): Promise<ItemsPage> => ({ ...PAGE, tabs, cards: [...PAGE.cards, horse] });
  await open({ items, wear, improveItem: async () => PAGE });
  await press(button("Horse"));
  expect(document.body.textContent).toContain("saddle name");
  await press(button("Put on"));
  expect(document.querySelector('[role="alert"]')?.textContent).toContain("could not be written");
});
