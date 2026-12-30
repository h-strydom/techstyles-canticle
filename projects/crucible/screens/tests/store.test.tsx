// @vitest-environment happy-dom
/* The Store: what can be unlocked, and what a press on Unlock asks of the core. */
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { type Door, openDoor } from "../src/door.ts";
import { Store } from "../src/store/store.tsx";
import type { Shop } from "../src/values.ts";
import { button, press } from "./drive.ts";
import { SHOP } from "./home.ts";

let root: Root;

async function open(door: Door): Promise<void> {
  document.body.innerHTML = "<div></div>";
  root = createRoot(document.querySelector("div") ?? document.body);
  await act(async () => root.render(<Store door={door} back={() => undefined} />));
}

beforeEach(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
});

afterEach(() => {
  act(() => root.unmount());
});

const unlockButton = (): HTMLButtonElement | null => document.querySelector(".card button");
const tile = (name: string): HTMLElement => {
  const found = document.querySelector(`.tile:has(span[title="${name}"])`);
  if (!(found instanceof HTMLElement)) {
    throw new Error(`No tile of ${name}`);
  }
  return found;
};

test("one that can be had is unlocked by a press, and then is yours", async () => {
  const bought: Shop = {
    ...SHOP,
    owned: 2,
    offers: SHOP.offers.map((each) => (each.card.name === "Near" ? { ...each, owned: true, ready: false } : each)),
  };
  const unlock = vi.fn<Door["unlock"]>(async () => bought);
  await open({ ...openDoor(), store: async () => SHOP, unlock });
  const before = document.body.textContent;
  await press(unlockButton() ?? button("Unlock Near"));
  expect(unlock).toHaveBeenCalledWith("Near");
  expect(document.body.textContent).not.toBe(before);
  expect(unlockButton()?.getAttribute("aria-disabled")).toBe("true");
});

test("one that cannot be had asks nothing of the core", async () => {
  const unlock = vi.fn<Door["unlock"]>(async () => SHOP);
  await open({ ...openDoor(), store: async () => SHOP, unlock });
  await press(tile("Far"));
  await press(unlockButton() ?? tile("Far"));
  expect(unlock).not.toHaveBeenCalled();
});

test("what the core refuses is said", async () => {
  await open({ ...openDoor(), store: async () => SHOP, unlock: async () => ({ ...SHOP, said: "Not today" }) });
  await press(unlockButton() ?? tile("Near"));
  expect(document.querySelector('[role="alert"]')?.textContent).toBe("Not today");
});
