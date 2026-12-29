// @vitest-environment happy-dom
import { expect, test, vi } from "vitest";
import * as parts from "../src/index.ts";
import { find, press, show } from "./page.ts";

test("every shared part is in the catalogue", async () => {
  const { SHARED } = await import("../src/catalogue/catalogue.tsx");
  const shown = new Set<unknown>(Object.values(SHARED).flatMap((entries) => entries.map((entry) => entry.part)));
  expect(Object.entries(parts).flatMap(([name, part]) => (shown.has(part) ? [] : [name]))).toEqual([]);
});

const catalogue = async () => {
  const { Catalogue, SHARED } = await import("../src/catalogue/catalogue.tsx");
  return <Catalogue title="Parts" groups={SHARED} />;
};

test("the catalogue renders, without a complaint", async () => {
  const complaints = vi.spyOn(console, "error");
  const page = show(await catalogue());
  expect(page.querySelectorAll(".entry").length).toBeGreaterThan(0);
  expect(complaints).not.toHaveBeenCalled();
});

test("the samples that act do act", async () => {
  const page = show(await catalogue());
  const button = (name: string): HTMLElement => {
    const found = [...page.querySelectorAll("button")].find((each) => each.textContent?.startsWith(name));
    return found ?? find("nothing");
  };
  for (const opener of ["Open a dialog", "Ask a question"]) {
    press(button(opener));
    expect(document.querySelector("dialog")).not.toBeNull();
    press(find('dialog button[class*="quiet"]'));
    expect(document.querySelector("dialog")).toBeNull();
  }
  press(page.querySelectorAll<HTMLElement>(".sample-frame nav button")[1] ?? page);
  expect(find(".sample-frame h2").textContent).toBe("Second");
});

test("the page shows the catalogue where it has a place for it", async () => {
  document.body.innerHTML = '<div id="root"></div>';
  const { act } = await import("react");
  await act(() => import("../src/catalogue/main.tsx"));
  expect(find("#root").childElementCount).toBeGreaterThan(0);
});
