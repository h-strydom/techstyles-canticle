// @vitest-environment happy-dom
import { act } from "react";
import { expect, test, vi } from "vitest";
import { OWN } from "../src/catalogue/groups.ts";
import * as parts from "../src/parts/index.ts";
import { find } from "./page.ts";

test("every part of Crucible is in the catalogue", () => {
  const shown = new Set<unknown>(Object.values(OWN).flatMap((entries) => entries.map((entry) => entry.part)));
  expect(Object.entries(parts).flatMap(([name, part]) => (shown.has(part) ? [] : [name]))).toEqual([]);
});

test("the page of Crucible shows its parts and the shared ones, without a complaint", async () => {
  const complaints = vi.spyOn(console, "error");
  document.body.innerHTML = '<div id="root"></div>';
  await act(() => import("../src/catalogue/main.tsx"));
  for (const part of [parts.Modifier, parts.Shield]) {
    expect(find(`section[aria-label="${part.name}"]`)).toBeDefined();
  }
  expect(find('section[aria-label="Button"]')).toBeDefined();
  expect(complaints).not.toHaveBeenCalled();
});
