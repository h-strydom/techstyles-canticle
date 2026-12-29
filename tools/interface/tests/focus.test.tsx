// @vitest-environment happy-dom
import { act, type ReactNode, useState } from "react";
import { expect, test } from "vitest";
import { Button, Frame } from "../src/index.ts";
import { find, press, show } from "./page.ts";

function LastMap(): ReactNode {
  const [first, setFirst] = useState(false);
  return first ? (
    <Button label="Last map" unavailable="There is no map before this one" />
  ) : (
    <Button label="Last map" onPress={() => setFirst(true)} />
  );
}

test("a button that becomes unavailable keeps the focus", () => {
  show(<LastMap />);
  const button = find("button");
  act(() => button.focus());
  press(button);
  expect(button.getAttribute("aria-disabled")).toBe("true");
  expect(find("button")).toBe(button);
  expect(document.activeElement).toBe(button);
});

function Menu(): ReactNode {
  const [open, setOpen] = useState(true);
  const entry = open ? { label: "Store", onOpen: () => setOpen(false) } : { label: "Store", unavailable: "Closed" };
  return (
    <Frame title="App" note="" entries={[entry]}>
      screen
    </Frame>
  );
}

test("a menu entry that closes keeps the focus", () => {
  show(<Menu />);
  const entry = find("nav button");
  act(() => entry.focus());
  press(entry);
  expect(find("nav button")).toBe(entry);
  expect(document.activeElement).toBe(entry);
});
