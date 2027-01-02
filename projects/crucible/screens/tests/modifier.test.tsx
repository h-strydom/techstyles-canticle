/** The chip of a modifier: its name, and the medal of one that comes in steps. */
import { expect, test } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import { Modifier } from "../src/parts/modifier.tsx";

const shown = (medal?: number): string =>
  renderToStaticMarkup(
    <Modifier kind="global" name="Lightning" text="Faster" {...(medal === undefined ? {} : { medal })} />,
  );

test.each([
  [1, "bronze"],
  [2, "silver"],
  [3, "gold"],
])("step %i has its own medal", (step, metal) => {
  expect(shown(step)).toContain(`badge-${metal}`);
});

test("a modifier without steps has no medal", () => {
  expect(shown()).toContain("Lightning");
  expect(shown()).not.toContain("badge");
});
