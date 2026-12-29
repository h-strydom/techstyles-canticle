// @vitest-environment happy-dom
import { act } from "react";
import { expect, test, vi } from "vitest";
import { Button, Dialog } from "../src/index.ts";
import { find, key, show } from "./page.ts";

const ACTIONS = <Button label="Yes" onPress={() => undefined} />;

function escape(): void {
  act(() => {
    find("dialog").dispatchEvent(new Event("cancel", { cancelable: true }));
  });
}

test("opens as a modal with the focus on its first action", () => {
  show(
    <Dialog title="Sure?" actions={ACTIONS} onClose={vi.fn<() => void>()}>
      text
    </Dialog>,
  );
  expect(find("dialog").hasAttribute("open")).toBe(true);
  expect(document.activeElement?.tagName).toBe("BUTTON");
});

test("asks to be closed on Escape", () => {
  const onClose = vi.fn<() => void>();
  show(
    <Dialog title="Sure?" actions={ACTIONS} onClose={onClose}>
      text
    </Dialog>,
  );
  escape();
  expect(onClose).toHaveBeenCalledOnce();
});

test("stays when it must be answered", () => {
  show(
    <Dialog title="Sure?" actions={ACTIONS} mustAnswer>
      text
    </Dialog>,
  );
  expect(key(find("button"), "Escape")).toBe(true);
  expect(key(find("button"), "Enter")).toBe(false);
  escape();
  expect(find("dialog").hasAttribute("open")).toBe(true);
});
