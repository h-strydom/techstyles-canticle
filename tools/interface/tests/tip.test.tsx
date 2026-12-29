// @vitest-environment happy-dom
import { act } from "react";
import { expect, test } from "vitest";
import { Button } from "../src/index.ts";
import { find, key, show } from "./page.ts";

/* happy-dom draws nothing, so the bubble only notes whether it was asked to open. */
function watch(bubble: HTMLElement): () => boolean {
  let open = false;
  Object.assign(bubble, {
    matches: () => open,
    togglePopover: (on: boolean) => {
      open = on;
    },
  });
  return () => open;
}

test("a tooltip opens from the keyboard and Escape takes only the tooltip", () => {
  show(<Button label="Roll again" hint="Free" onPress={() => undefined} />);
  const open = watch(find('[role="tooltip"]'));
  act(() => find("button").focus());
  expect(open()).toBe(true);
  expect(key(find("button"), "Escape")).toBe(true);
  expect(open()).toBe(false);
  // With no tooltip left, Escape is for whatever is around the button.
  expect(key(find("button"), "Escape")).toBe(false);
  act(() => find("button").blur());
  act(() => find("button").focus());
  act(() => find("button").blur());
  expect(open()).toBe(false);
});
