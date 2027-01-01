// @vitest-environment happy-dom
/* The Crown Shop: its levels in blocks, what a press on Buy asks of the core, and the refund that is asked first. */
import { expect, test, vi } from "vitest";
import { type Door, openDoor } from "../src/door.ts";
import { CrownShopPage } from "../src/store/crowns.tsx";
import type { CrownShop, CrownUpgrade } from "../src/values.ts";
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

const [FIRST] = CROWNS.upgrades;
if (FIRST === undefined) {
  throw new Error("The shop of the test sells nothing.");
}
const SECOND: CrownUpgrade = { ...FIRST, id: "lost_arts", name: "Lost Arts", max: 1, level: 1, price: 0 };
const MORE: CrownShop = {
  ...CROWNS,
  tabs: [...CROWNS.tabs, { title: "Runs", lines: ["runs"] }],
  upgrades: [
    { ...FIRST, level: 1, lock: "Not enough Crowns", refund: 90 },
    { ...SECOND, action: "At its highest", after: "", now: "Pick a Lost Art", lock: "It is at its highest" },
    { ...SECOND, id: "swaps", name: "Change of Route", tab: "runs", level: 0, price: 2 },
  ],
};

test("another upgrade and another tab are picked, and each says where it stands", async () => {
  await open({ crownShop: async () => MORE });
  expect(document.querySelector(".choose-picked")?.textContent).toContain("Level 1 of 3");
  const main = [...document.querySelectorAll<HTMLElement>(".shelves-about .button")].at(-1);
  expect(main?.getAttribute("aria-disabled")).toBe("true");
  await press(button("Lost Arts"));
  const about = document.querySelector(".shelves-about");
  expect(about?.textContent).toContain("Pick a Lost Art");
  expect(about?.querySelector(".price")?.textContent).toContain("None");
  await press([...document.querySelectorAll<HTMLElement>('[role="tab"]')][1] ?? document.body);
  expect(document.querySelector(".choose-picked")?.textContent).toContain("Change of Route");
});

test("a refund can be kept back, and a purchase that fails or is pressed twice is told apart", async () => {
  const refund = vi.fn<Door["refund"]>(async () => CROWNS);
  await open({ crownShop: async () => MORE, refund });
  await press(button("Refund 90 Glory"));
  await press(button("Keep it"));
  expect(document.querySelector("dialog")).toBeNull();
  expect(refund).not.toHaveBeenCalled();

  const buyCrown = vi.fn<Door["buyCrown"]>(async () => {
    throw new Error("Your save could not be written");
  });
  await open({ buyCrown });
  await press(buy());
  expect(document.querySelector('[role="alert"]')?.textContent).toContain("could not be written");

  const slow = vi.fn<Door["buyCrown"]>(() => new Promise(() => undefined));
  await open({ buyCrown: slow });
  await press(buy());
  await press(buy());
  expect(slow).toHaveBeenCalledTimes(1);
});
