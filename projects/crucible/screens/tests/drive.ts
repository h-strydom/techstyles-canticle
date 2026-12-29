/* Presses and waits on a page that answers by itself. */
import { act } from "react";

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
