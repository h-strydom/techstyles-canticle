// @vitest-environment happy-dom
/* History in the states that take many battles to reach: none, nine, a loss, eight players. */
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, expect, test } from "vitest";
import type { Door } from "../src/door.ts";
import { HistoryPage } from "../src/history/history.tsx";
import type { History, Past } from "../src/values.ts";
import { button, press, until } from "./drive.ts";

const past = (name: string, down: boolean[] = [true]): Past => ({
  art: "arabia",
  name,
  won: down.every(Boolean),
  about: "Moderate",
  marks: down.map((fell, at) => ({ name: `Civ ${at}`, art: "franks", down: fell })),
  glory: 0,
  shards: 0,
  items: "",
});

let root: Root | null = null;

async function open(history: History): Promise<void> {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  const door: Pick<Door, "history"> = { history: async () => history };
  document.body.innerHTML = '<div id="root"></div>';
  const made = createRoot(document.getElementById("root") ?? document.body);
  root = made;
  await act(async () => made.render(<HistoryPage door={door} />));
}

afterEach(() => act(() => root?.unmount()));

const count = (selector: string): number => document.querySelectorAll(selector).length;
const names = (): string[] => [...document.querySelectorAll(".past h2")].map((each) => each.textContent);

test("without a battle there are eight empty places and one page", async () => {
  await open({ won: "0 of 0 won", kept: "", battles: [], statistics: [] });
  expect([count(".past"), count(".no-past")]).toEqual([0, 8]);
  expect(button("Next page").disabled).toBe(true);
});

test("nine battles take a second page, whose other places stay empty", async () => {
  const battles = Array.from({ length: 9 }, (_, at) => past(`Map ${at}`));
  await open({ won: "9 of 9 won", kept: "", battles, statistics: [] });
  await until(() => count(".past") === 8);
  await press(button("Next page"));
  expect(names()).toEqual(["Map 8"]);
  expect(count(".no-past")).toBe(7);
});

test("who stood is told apart from who fell, also with seven enemies", async () => {
  await open({
    won: "0 of 1 won",
    kept: "",
    battles: [past("Arabia", [true, false, false, false, false, false, false])],
    statistics: [],
  });
  await until(() => count(".past-marks img") === 7);
  expect(count(".past-marks .stood")).toBe(6);
});

test("a figure without a value is not shown as 0", async () => {
  const figures = [{ name: "Kills", value: "", note: "", art: "" }];
  await open({ won: "1 of 1 won", kept: "", battles: [past("Arabia")], statistics: [{ title: "War", figures }] });
  await press(button("Statistics"));
  expect(document.querySelector(".figure")?.textContent).not.toMatch(/\d/);
});

test("a figure that is known to be none says so", async () => {
  const figures = [{ name: "Nemesis", value: "", note: "none yet", art: "" }];
  await open({ won: "1 of 1 won", kept: "", battles: [past("Arabia")], statistics: [{ title: "War", figures }] });
  await press(button("Statistics"));
  expect(document.querySelector(".figure-note")?.textContent).toBe("none yet");
});
