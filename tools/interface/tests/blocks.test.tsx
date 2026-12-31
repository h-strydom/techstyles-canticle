// @vitest-environment happy-dom
/* One block stands for each level, and as many are filled as the level reached. */
import { act } from "react";
import { createRoot } from "react-dom/client";
import { expect, test } from "vitest";
import { Blocks } from "../src/index.ts";

test("there is a block for each level, and the reached ones are filled", async () => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  const root = createRoot(document.body);
  await act(async () => root.render(<Blocks filled={3} total={4} label="3 of 4" />));
  expect(document.querySelectorAll(".block")).toHaveLength(4);
  expect(document.querySelectorAll(".block.filled")).toHaveLength(3);
  await act(async () => root.unmount());
});
