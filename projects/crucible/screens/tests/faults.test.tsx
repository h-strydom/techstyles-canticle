// @vitest-environment happy-dom
import { expect, it, vi } from "vitest";

import { reportFaults } from "../src/door.ts";

it("tells the core what goes wrong in the page, and not without end", () => {
  const pageError = vi.fn<(message: string, where: string, trace: string) => Promise<null>>();
  Object.assign(window, { pywebview: { api: { page_error: pageError } } });
  reportFaults();

  window.dispatchEvent(new ErrorEvent("error", { message: "broke", error: new Error("broke") }));
  window.dispatchEvent(Object.assign(new Event("unhandledrejection"), { reason: "refused" }));
  expect(pageError.mock.calls.map((told) => told[0])).toEqual(["broke", "refused"]);

  for (let turn = 0; turn < 200; turn += 1) {
    window.dispatchEvent(new ErrorEvent("error", { message: "again" }));
  }
  expect(pageError.mock.calls.length).toBeLessThan(200);
});
