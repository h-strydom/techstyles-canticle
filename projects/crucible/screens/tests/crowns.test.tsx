// @vitest-environment happy-dom
/* The Crown Shop: its levels in blocks, what a press on Buy asks of the core, and the refund that is asked first. */
import { expect, test, vi } from "vitest";
import { type Door, openDoor } from "../src/door.ts";
import { CrownShopPage } from "../src/store/crowns.tsx";
import type { CrownShop } from "../src/values.ts";
import { button, press, show } from "./drive.ts";
import { CROWNS } from "./home.ts";

const open = async (more: Partial<Door> = {}): Promise<void> => {
  const door = { ...openDoor(), crownShop: async () => CROWNS, ...more };
  await show(<CrownShopPage door={door} />);
};

const buy = (): HTMLElement => document.querySelector<HTMLElement>(".shelves-about .button") ?? document.body;

test("an upgrade shows a block for each level, its price and every level in words", async () => {
  await open();
  expect(document.querySelector(".ware .blocks")?.querySelectorAll(".block")).toHaveLength(3);
  expect(document.querySelector(".ware-corner")?.textContent).toBe("3");
  expect(document.body.textContent).toContain("Swap 3 civ bonuses");
});

test("a press buys the picked one", async () => {
  const buyCrown = vi.fn<Door["buyCrown"]>(async () => CROWNS);
  await open({ buyCrown });
  await press(buy());
  expect(buyCrown).toHaveBeenCalledWith("civ_bonuses");
});

test("a refund of the Glory Store is asked before it is done", async () => {
  const found: CrownShop = { ...CROWNS, upgrades: CROWNS.upgrades.map((one) => ({ ...one, refund: 90 })) };
  const refund = vi.fn<Door["refund"]>(async () => CROWNS);
  await open({ crownShop: async () => found, refund });
  await press(button("Refund 90 Glory"));
  expect(refund).not.toHaveBeenCalled();
  await press([...document.querySelectorAll<HTMLElement>("dialog button")].at(-1) ?? document.body);
  expect(refund).toHaveBeenCalledOnce();
});

test("what an open run does not have yet is said on its panel", async () => {
  const note = "From your next run";
  const found: CrownShop = { ...CROWNS, upgrades: CROWNS.upgrades.map((one) => ({ ...one, note })) };
  await open({ crownShop: async () => found });
  expect(document.querySelector(".shelves-about")?.textContent).toContain(note);
});
