// @vitest-environment happy-dom
import { expect, test } from "vitest";
import { Pager } from "../src/index.ts";
import { show } from "./page.ts";

const labels = (): string[] => [...document.querySelectorAll(".pager-pages > *")].map((each) => each.textContent ?? "");

test.each([0, 18, 37])("of 38 pages, on page %s, the first, the last and those around it are shown", async (page) => {
  await show(<Pager page={page} pages={38} onPage={() => undefined} />);
  const shown = labels();
  expect(shown).toHaveLength(9);
  expect(shown).toEqual(expect.arrayContaining(["1", "38", String(page + 1)]));
});
