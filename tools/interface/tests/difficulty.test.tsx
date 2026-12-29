// @vitest-environment happy-dom
import { type ReactNode, useState } from "react";
import { expect, test } from "vitest";
import { Difficulty } from "../src/index.ts";
import { find, press, show } from "./page.ts";

function Scale(): ReactNode {
  const [at, setAt] = useState(1);
  return <Difficulty label="Difficulty" steps={["Easy", "Middle", "Hard"]} at={at} onChange={setAt} />;
}

const chosen = (): string | null => find("input:checked").getAttribute("aria-label");

test("the arrows move one step and stop at the ends", () => {
  show(<Scale />);
  press(find('[aria-label="Higher"]'));
  press(find('[aria-label="Higher"]'));
  expect(chosen()).toBe("Hard");
  expect(find('[aria-label="Higher"]').getAttribute("aria-disabled")).toBe("true");
  press(find('[aria-label="Lower"]'));
  expect(chosen()).toBe("Middle");
});

test("a press on the bar jumps, and the bar is one group of choices", () => {
  show(<Scale />);
  press(find('input[aria-label="Easy"]'));
  expect(chosen()).toBe("Easy");
  const names = [...document.querySelectorAll("input[type=radio]")].map((each) => each.getAttribute("name"));
  expect(new Set(names).size).toBe(1);
  expect(find('[aria-label="Lower"]').getAttribute("aria-disabled")).toBe("true");
});
