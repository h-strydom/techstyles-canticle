// @vitest-environment happy-dom
import { expect, test } from "vitest";
import { Hint, PickCard } from "../src/index.ts";
import { find, show } from "./page.ts";

test("a card that is picked holds no second stop for Tab, and its name is its text", () => {
  show(
    <PickCard onPick={() => undefined}>
      <b>Three more Villagers</b>
      <Hint tip={{ title: "Franks" }} label="Franks" className="x">
        F
      </Hint>
    </PickCard>,
  );
  const card = find("button");
  expect(card.querySelector("[tabindex]")).toBeNull();
  expect(card.getAttribute("aria-label")).toBeNull();
  expect(card.textContent).toContain("Three more Villagers");
});
