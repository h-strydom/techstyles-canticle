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
