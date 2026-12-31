// @vitest-environment happy-dom
/* The Glory Store: its two tabs and pages, and what a press on Buy asks of the core. */
import { act } from "react";
import { expect, test, vi } from "vitest";
import { type Door, openDoor } from "../src/door.ts";
import { GloryStore } from "../src/store/glory.tsx";
import { button, press, show } from "./drive.ts";
import { GLORY } from "./home.ts";

const open = async (more: Partial<Door> = {}): Promise<void> => {
  const door = { ...openDoor(), gloryStore: async () => GLORY, ...more };
  await show(<GloryStore door={door} />);
};

const names = (): string[] => [...document.querySelectorAll(".ware > b")].map((each) => each.textContent);
const tab = (at: number): HTMLElement => document.querySelectorAll<HTMLElement>('[role="tab"]')[at] ?? document.body;
const buy = (): HTMLElement => document.querySelector<HTMLElement>(".card .button") ?? document.body;

test("eighteen places stand on every page, and the rest is on the next", async () => {
  await open();
  const first = names();
  await press(button("Next page"));
  expect(names().length).toBeGreaterThan(0);
  expect(names().some((name) => first.includes(name))).toBe(false);
  expect(document.querySelectorAll(".ware, .no-ware")).toHaveLength(18);
});

test("the arrow keys turn from tab to tab, and each has its own upgrades", async () => {
  await open();
  expect(names()).not.toContain("forever");
  await act(async () => tab(0).dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true })));
  expect(names()).toEqual(["forever"]);
  expect(document.activeElement).toBe(tab(1));
});

test("a press buys the picked one, and one that is too dear asks nothing", async () => {
  const buyUpgrade = vi.fn<Door["buyUpgrade"]>(async () => GLORY);
  await open({ buyUpgrade });
  await press(buy());
  expect(buyUpgrade).toHaveBeenCalledWith("near");
  buyUpgrade.mockClear();
  await press(button("dear"));
  await press(buy());
  expect(buyUpgrade).not.toHaveBeenCalled();
});

test("a finished upgrade shows a block for each level, and a tab is there only once something is in it", async () => {
  await open({ gloryStore: async () => ({ ...GLORY, upgrades: GLORY.upgrades.filter((one) => one.max > 0) }) });
  expect(document.querySelector(".ware .blocks")?.querySelectorAll(".block")).toHaveLength(5);
  expect(document.querySelectorAll('[role="tab"]')).toHaveLength(1);
});
