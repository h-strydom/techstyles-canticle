// @vitest-environment happy-dom
import { expect, test, vi } from "vitest";
import { Button, Frame, PickCard, Slot } from "../src/index.ts";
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
    <PickCard onPick={onPick}>
      <b>Head start</b>
    </PickCard>,
  );
  press(find("button"));
  expect(onPick).toHaveBeenCalledOnce();
});

test("a slot is picked, and a fixed one says that it cannot be", () => {
  const onPick = vi.fn<() => void>();
  show(
    <Slot height="tall" picture={null} tip={TIP} onPick={onPick}>
      name
    </Slot>,
  );
  press(find("button"));
  expect(onPick).toHaveBeenCalledOnce();
  show(
    <Slot height="short" picture={null} tip={TIP} fixed>
      name
    </Slot>,
  );
  expect(find("button").getAttribute("aria-disabled")).toBe("true");
});

test("the menu opens a place, marks the one that is open and passes over a closed one", () => {
  const onOpen = vi.fn<() => void>();
  const page = show(
    <Frame
      title="App"
      note="a note"
      entries={[
        { label: "First", current: true, onOpen: vi.fn<() => void>() },
        { label: "Second", count: { number: 120, of: "runs waiting" }, onOpen },
        { label: "Store", unavailable: "Not open yet" },
      ]}
    >
      <p>screen</p>
    </Frame>,
  );
  const [first, second, closed] = [...page.querySelectorAll<HTMLElement>("nav button")];
  expect(first?.getAttribute("aria-current")).toBe("page");
  expect(second?.getAttribute("aria-current")).toBeNull();
  // Over 99 the room shows less, and the whole number is still said.
  expect(second?.textContent).toContain("99+");
  expect(second?.textContent).toContain("120 runs waiting");
  press(second ?? page);
  expect(onOpen).toHaveBeenCalledOnce();
  expect(closed?.getAttribute("aria-disabled")).toBe("true");
});
