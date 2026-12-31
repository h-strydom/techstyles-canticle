// @vitest-environment happy-dom
import { expect, test } from "vitest";
import { CornerSign, Modifier, OddsBar, PayKinds, Payouts, PlaceCard } from "../src/parts/index.ts";
import { find, show } from "./page.ts";

const width = (kind: string): number => Number(find(`.odds-${kind}`).getAttribute("width"));

test("the bar gives each kind a part by how often it comes, and never a figure", () => {
  const page = show(
    <OddsBar
      label="Glory, then an item"
      shares={[
        { kind: "glory", weight: 90 },
        { kind: "item", weight: 10 },
      ]}
    />,
  );
  expect(width("glory")).toBeGreaterThan(width("item"));
  expect(width("item")).toBeGreaterThan(0);
  expect(page.textContent).not.toMatch(/\d/);
  expect(find(".odds").getAttribute("aria-label")).toBe("Glory, then an item");
});

test("a corner with nothing keeps its frame without a picture, and still says what holds", () => {
  const page = show(<CornerSign title="Landmark" name="No landmark" lines={["No landmark"]} at="top-left" />);
  expect(page.querySelector("img")).toBeNull();
  expect(page.querySelector(".corner-picture")).not.toBeNull();
  expect(find('[role="note"]').getAttribute("aria-label")).toContain("Landmark");
  show(<CornerSign title="Goal" name="Conquer" lines={["Defeat every enemy"]} art="a.webp" at="top-left" />);
  expect(find("img.corner-picture").getAttribute("src")).toBe("a.webp");
});

test("a place says who sits there and whose it is", () => {
  show(<PlaceCard name="Goths" note="Enemy" />);
  expect(find("section").getAttribute("aria-label")).toMatch(/Enemy.*Goths/);
});

test("after a battle the amounts are exact, each beside who paid it", () => {
  show(
    <Payouts
      rows={[
        {
          who: "Goths fell",
          enemy: { name: "Goths", art: undefined },
          paid: { kind: "glory", amount: 340, name: "Glory" },
        },
        { who: "For the win", paid: { kind: "item", name: "Padded Jerkin" } },
      ]}
    />,
  );
  const rows = [...document.querySelectorAll(".payouts li")];
  expect(rows[0]?.textContent).toMatch(/Goths.*340/);
  expect(rows[1]?.textContent).toContain("Padded Jerkin");
  expect(rows.map((row) => row.classList.contains("on-top"))).toEqual([false, true]);
});

test("a kind with more to know has a tooltip, and the others have none", () => {
  show(
    <PayKinds
      kinds={[
        { kind: "glory", name: "Glory" },
        { kind: "item", name: "Item", tip: "Soon" },
      ]}
    />,
  );
  expect(document.querySelectorAll('[role="tooltip"]')).toHaveLength(1);
  expect(find('[role="tooltip"]').textContent).toContain("Soon");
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
