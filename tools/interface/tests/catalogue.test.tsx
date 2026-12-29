// @vitest-environment happy-dom
import { expect, test, vi } from "vitest";
import { find, press, show } from "./page.ts";

test("the catalogue renders every part in every state, without a complaint", async () => {
  const complaints = vi.spyOn(console, "error");
  const { Catalogue } = await import("../src/catalogue/catalogue.tsx");
  const page = show(<Catalogue />);
  expect(page.querySelectorAll(".entry").length).toBeGreaterThan(0);
  expect(complaints).not.toHaveBeenCalled();
});

test("the samples that act do act", async () => {
  const { Catalogue } = await import("../src/catalogue/catalogue.tsx");
  const page = show(<Catalogue />);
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
  expect(find(".sample-frame h2").textContent).toBe("The Crucible");
});

test("the page shows the catalogue where it has a place for it", async () => {
  document.body.innerHTML = '<div id="root"></div>';
  const { act } = await import("react");
  await act(() => import("../src/catalogue/main.tsx"));
  expect(find("#root").childElementCount).toBeGreaterThan(0);
});
