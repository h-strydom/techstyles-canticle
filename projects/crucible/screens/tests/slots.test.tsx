// @vitest-environment happy-dom
import { expect, test } from "vitest";
import { BoonSlot, ItemSlot, Marks, PieceSlot } from "../src/parts/index.ts";
import { find, show } from "./page.ts";

const TIP = { title: "Throwing Axeman" };

test("a slot is a button, and a fixed one says that it cannot be changed", () => {
  show(<PieceSlot name="Axeman" detail="Unit" level="normal" picture={{ art: "a" }} tip={TIP} fixed />);
  expect(find("button").getAttribute("aria-disabled")).toBe("true");
  show(<ItemSlot name="Boots" level="rare" art="a" tip={TIP} onPick={() => undefined} />);
  expect(find("button").getAttribute("aria-disabled")).toBe("false");
  expect(find("button").textContent).toContain("Boots");
});

test("a place for a boon shows the boon once it is won", () => {
  const open = show(<BoonSlot after="battle II" />);
  expect(open.querySelector('[role="note"]')).toBeNull();
  show(<BoonSlot boon={{ name: "Plate mail", text: "Better armour" }} />);
  expect(find('[role="note"]').textContent).toContain("Plate mail");
});

test("there are as many marks as the core says", () => {
  const page = show(<Marks count={2} of={5} what="wins" />);
  expect(page.querySelectorAll("i")).toHaveLength(5);
  expect(page.querySelectorAll("i.on")).toHaveLength(2);
});
