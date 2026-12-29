// @vitest-environment happy-dom
import { expect, test } from "vitest";
import { Amounts, Estimate, ForEveryone, Modifier } from "../src/parts/index.ts";
import { find, show } from "./page.ts";

const word = (): string | undefined => find('[role="note"]').getAttribute("aria-label")?.split(",")[0];

test("an estimate has other words for the least and the most, and never a figure", () => {
  show(<Estimate share={-1} />);
  const least = word();
  const page = show(<Estimate share={2} />);
  expect(word()).not.toBe(least);
  expect(page.textContent).not.toMatch(/\d/);
});

test("after a win the amounts are exact, and an item has its name", () => {
  const page = show(
    <Amounts
      paid={[
        { kind: "glory", amount: 340 },
        { kind: "item", name: "Padded Jerkin" },
      ]}
    />,
  );
  expect(page.textContent).toContain("340");
  expect(page.textContent).toContain("Padded Jerkin");
});

test("each kind of modifier is named in words, and its tooltip says on whom it falls", () => {
  show(<Modifier kind="curse" name="Horde" text="Cheaper army" on="Goths" raises="a lot" />);
  expect(find('[role="note"]').getAttribute("aria-label")).toMatch(/Curse.*Horde/);
  expect(find('[role="tooltip"]').textContent).toContain("Goths");
  show(<Modifier kind="boon" name="Head start" text="More Villagers" lowers="a little" />);
  expect(find('[role="note"]').getAttribute("aria-label")).toMatch(/Boon/);
  show(<Modifier kind="global" name="No walls" text="Nobody builds walls" when="in this battle" />);
  expect(find('[role="note"]').getAttribute("aria-label")).toMatch(/Global/);
});

test("the bar of what is Global says so when there is nothing", () => {
  const page = show(<ForEveryone modifiers={[]} />);
  expect(page.querySelector('[role="note"]')).toBeNull();
  expect(page.textContent).toContain("Global");
});
