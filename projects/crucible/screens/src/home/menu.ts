/* The menu before a game is open. */
import type { MenuEntry } from "interface";
import type { Saves } from "./use-home.ts";

export type Page = "saves" | "new";

const current = (): void => undefined;

export function homeMenu(saves: Saves, page: Page, go: (page: Page) => void): MenuEntry[] {
  const last = saves.home?.last ?? "";
  const onward: MenuEntry[] = last === "" ? [] : [{ label: "Continue", onOpen: () => saves.open(last) }];
  const place = (label: string, to: Page): MenuEntry => ({
    label,
    current: page === to,
    onOpen: page === to ? current : () => go(to),
  });
  return [
    ...onward,
    place("New game", "new"),
    place("Saves", "saves"),
    { label: "How it works", unavailable: "Not written yet." },
  ];
}
