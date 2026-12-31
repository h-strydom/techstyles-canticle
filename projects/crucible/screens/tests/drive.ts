/* Presses and waits on a page that answers by itself. */
import { act, type ReactNode } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach } from "vitest";

let root: Root | undefined;

/** Put a part on a page of its own, which goes away when the test ends. */
export async function show(node: ReactNode): Promise<void> {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });
  act(() => root?.unmount());
  document.body.innerHTML = "<div></div>";
  const made = createRoot(document.querySelector("div") ?? document.body);
  root = made;
  await act(async () => made.render(node));
}

afterEach(() => {
  act(() => root?.unmount());
  root = undefined;
});

export function button(label: string): HTMLButtonElement {
  const all = [...document.querySelectorAll("button")];
  const found = all.find((each) => each.getAttribute("aria-label") === label || each.textContent.startsWith(label));
  if (found === undefined) {
    throw new Error(`There is no button ${label}`);
  }
  return found;
}

export const dialog = (): HTMLDialogElement | null => document.querySelector("dialog");

export async function press(on: HTMLElement): Promise<void> {
  await act(async () => on.click());
}

const tick = (): Promise<unknown> => act(() => new Promise((done) => setTimeout(done, 5)));

/* The test's own time limit ends this when it never comes true. */
export async function until(holds: () => boolean): Promise<void> {
  if (!holds()) {
    await tick();
    await until(holds);
  }
}
