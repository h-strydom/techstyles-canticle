// @vitest-environment happy-dom
import { expect, test, vi } from "vitest";
import { BoonSlot, Button, Frame, ItemSlot, PickCard, PieceSlot } from "../src/index.ts";
import { find, press, show } from "./page.ts";

const TIP = { title: "Throwing Axeman" };

test("a button does its thing", () => {
  const onPress = vi.fn<() => void>();
  show(<Button label="Roll" onPress={onPress} />);
  press(find("button"));
  expect(onPress).toHaveBeenCalledOnce();
});

test("an unavailable button stays reachable and says why", () => {
  show(<Button label="Last map" unavailable="There is none before this one" />);
  const button = find("button");
  expect(button.getAttribute("aria-disabled")).toBe("true");
  expect(button.hasAttribute("disabled")).toBe(false);
  const tip = document.getElementById(button.getAttribute("aria-describedby") ?? "");
  expect(tip?.textContent).toContain("There is none before this one");
});

test("a card is picked as a whole", () => {
  const onPick = vi.fn<() => void>();
  show(
    <PickCard label="Head start" onPick={onPick}>
      <b>Head start</b>
    </PickCard>,
  );
  press(find("button"));
  expect(onPick).toHaveBeenCalledOnce();
});

test("a slot is picked, and a fixed one says that it cannot be", () => {
  const onPick = vi.fn<() => void>();
  show(<PieceSlot name="Axeman" detail="Unit" level="normal" picture={{ art: "a" }} tip={TIP} onPick={onPick} />);
  press(find("button"));
  expect(onPick).toHaveBeenCalledOnce();
  show(<ItemSlot name="Boots" level="rare" art="a" tip={TIP} fixed />);
  expect(find("button").getAttribute("aria-disabled")).toBe("true");
});

test("a place for a boon shows the boon once it is won", () => {
  const open = show(<BoonSlot after="battle II" />);
  expect(open.querySelector('[role="note"]')).toBeNull();
  show(<BoonSlot boon={{ name: "Plate mail", text: "Better armour" }} />);
  expect(find('[role="note"]').textContent).toContain("Plate mail");
});

test("the menu opens a place, marks the one that is open and passes over a closed one", () => {
  const onOpen = vi.fn<() => void>();
  const page = show(
    <Frame
      title="Crucible"
      note="a game"
      entries={[
        { label: "Grand Melee", current: true, onOpen: vi.fn<() => void>() },
        { label: "The Crucible", count: 2, onOpen },
        { label: "Store", unavailable: "Not open yet" },
      ]}
    >
      <p>screen</p>
    </Frame>,
  );
  const [melee, crucible, store] = [...page.querySelectorAll<HTMLElement>("nav button")];
  expect(melee?.getAttribute("aria-current")).toBe("page");
  expect(crucible?.getAttribute("aria-current")).toBeNull();
  press(crucible ?? page);
  expect(onOpen).toHaveBeenCalledOnce();
  expect(store?.getAttribute("aria-disabled")).toBe("true");
});
