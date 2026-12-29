/* A page to render into. Each test file says `@vitest-environment happy-dom` itself. */
import { act, type ReactNode } from "react";
import { createRoot } from "react-dom/client";

Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true });

export function show(part: ReactNode): HTMLElement {
  document.body.innerHTML = "<div></div>";
  const place = find("body > div");
  act(() => createRoot(place).render(part));
  return place;
}

export function find(selector: string): HTMLElement {
  const found = document.querySelector<HTMLElement>(selector);
  if (!found) {
    throw new Error(`Nothing on the page is ${selector}`);
  }
  return found;
}

export function press(element: HTMLElement): void {
  act(() => element.click());
}

/** Press a key on an element, and say whether the page kept the browser from acting on it. */
export function key(element: HTMLElement, name: string): boolean {
  const event = new KeyboardEvent("keydown", { key: name, bubbles: true, cancelable: true });
  act(() => {
    element.dispatchEvent(event);
  });
  return event.defaultPrevented;
}
