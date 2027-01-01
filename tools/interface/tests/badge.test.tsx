// @vitest-environment happy-dom
/* One circle for every notice: it shows a symbol or a number, and a number that is too long is cut short. */
import { act, type ReactNode } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, test } from "vitest";
import { Badge, Tabs } from "../src/index.ts";

let root: Root;
beforeEach(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  root = createRoot(document.body);
});
afterEach(async () => {
  await act(async () => root.unmount());
});

const show = async (part: ReactNode): Promise<void> => act(async () => root.render(part));

test("a symbol is drawn, and a number is written and read out with its words", async () => {
  await show(<Badge sign="new" corner="top" />);
  expect(document.querySelector(".badge.on-top svg")).not.toBeNull();
  await show(<Badge sign={120} says="120 things waiting" />);
  expect(document.querySelector(".badge svg")).toBeNull();
  expect(document.querySelector(".badge [aria-hidden]")?.textContent).toBe("99+");
  expect(document.querySelector(".badge .unseen")?.textContent).toBe("120 things waiting");
});

test("a tab shows how many things in it wait, and nothing when none does", async () => {
  const tabs = [
    { id: "one", name: "One", waiting: 2 },
    { id: "two", name: "Two" },
  ];
  await show(<Tabs label="Pages" tabs={tabs} open="one" onOpen={() => undefined} />);
  const shown = [...document.querySelectorAll('[role="tab"]')].map(
    (tab) => tab.querySelector(".badge [aria-hidden]")?.textContent,
  );
  expect(shown).toEqual(["2", undefined]);
});
