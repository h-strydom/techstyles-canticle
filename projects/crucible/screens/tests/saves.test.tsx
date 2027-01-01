// @vitest-environment happy-dom
/* The home page: what each press asks of the core, and what is said when something does not work. */
import { act } from "react";
import { expect, test, vi } from "vitest";
import { App } from "../src/app.tsx";
import { type Door, openDoor } from "../src/door.ts";
import type { Home, Match, Screen } from "../src/values.ts";
import { button, dialog, press, show } from "./drive.ts";
import { CHOICE, HOME, SAVE, saveCalls } from "./home.ts";

const noItems = async () => ({ tabs: [], cards: [], slots: [] });
const NO_MATCH: Match = {
  state: "none",
  sample: false,
  title: "",
  lines: [],
  fallen: [],
  paid: [],
  wins: null,
  watch: false,
};

const SCREEN: Screen = {
  sample: false,
  notice: "",
  difficulties: ["Easiest"],
  difficulty: 0,
  wins: { count: 0, of: 3, words: "3 more", tip: "tip", runs: 0, crucible: false },
  own: { name: "Britons", art: "britons", unit: "", items: "", pieces: "", change: false, lock: "" },
  levels: { potential: 0, potential_max: 0, potential_tip: "", chaos: 0, chaos_max: 0, chaos_tip: "" },
  recalculate: false,
  board: null,
  empty: "Nobody to fight.",
  can_bring_back: false,
  menu: [],
  fought: 0,
};

const never = (): Promise<never> => new Promise<never>(() => undefined);

function fake(more: Partial<Door> = {}): Door {
  const screen = async (): Promise<Screen> => SCREEN;
  const match = async (): Promise<Match> => NO_MATCH;
  return {
    ...saveCalls(),
    history: async () => ({ won: "0 of 0 won", kept: "", battles: [], statistics: [] }),
    items: noItems,
    wear: noItems,
    improveItem: noItems,
    screen,
    roll: screen,
    back: screen,
    difficulty: screen,
    levels: screen,
    recalculate: screen,
    play: match,
    match,
    pretend: match,
    seen: match,
    drop: match,
    again: match,
    opened: screen,
    takeLoss: match,
    yourCivs: never,
    playAs: never,
    chooseCiv: never,
    options: never,
    swap: never,
    twice: never,
    lostArt: never,
    setAge: never,
    setVersion: never,
    improve: never,
    ...more,
  };
}

const open = (door: Door): Promise<void> => show(<App door={door} />);

const said = (): string => document.querySelector("output")?.textContent ?? "";
const menu = (): string[] => [...document.querySelectorAll("nav button")].map((each) => each.textContent);
/* The one name and the one box of the page. */
function only(selector: string): HTMLInputElement | HTMLTextAreaElement {
  const found = document.querySelector(selector);
  if (!(found instanceof HTMLInputElement || found instanceof HTMLTextAreaElement)) {
    throw new Error(`Nothing on the page is ${selector}`);
  }
  return found;
}
const field = (): HTMLInputElement | HTMLTextAreaElement => only(".name-field");
const box = (): HTMLTextAreaElement | HTMLInputElement => only("textarea");

async function write(text: string): Promise<void> {
  await act(async () => {
    // React notices a new value only when it was set past its own watch on the element.
    Reflect.set(HTMLTextAreaElement.prototype, "value", text, box());
    box().dispatchEvent(new Event("input", { bubbles: true }));
  });
}

/* Drops a file on the window, or with no file something else, such as a piece of text. */
async function drop(type: string, files: File[], kinds: string[] = ["Files"]): Promise<Event> {
  const event = new Event(type, { bubbles: true, cancelable: true });
  Object.defineProperty(event, "dataTransfer", { value: { types: kinds, files } });
  await act(async () => {
    window.dispatchEvent(event);
  });
  return event;
}

test("without a save there is nothing to continue", async () => {
  await open(fake({ home: async () => ({ ...HOME, saves: [], last: "" }) }));
  expect(menu()).not.toContain("Continue");
  expect(menu()).toContain("New game");
  expect(document.querySelectorAll(".row")).toHaveLength(0);
});

test.each(["Continue", "Play"])("%s leads to the table, and Saves leads back", async (label) => {
  const home = vi.fn<Door["home"]>(async () => HOME);
  await open(fake({ home }));
  await press(button(label));
  expect(document.body.textContent).toContain("Nobody to fight.");
  await press(button("Saves"));
  expect(document.querySelectorAll(".row")).toHaveLength(1);
  expect(home).toHaveBeenCalledTimes(2); // what was won meanwhile shows
});

test("a file that cannot be read can only be deleted", async () => {
  const bad = { ...SAVE, id: "b", name: "Unreadable save", problem: "The file is damaged." };
  const openSave = vi.fn<Door["open"]>();
  await open(fake({ home: async () => ({ ...HOME, saves: [bad], last: "" }), open: openSave }));
  for (const label of ["Play", "Export"]) {
    expect(button(label).getAttribute("aria-disabled")).toBe("true");
  }
  await press(button("Play"));
  expect(openSave).not.toHaveBeenCalled();
  expect(button("Delete").getAttribute("aria-disabled")).toBe("false");
  expect(document.querySelector(".name-field")).toBeNull();
});

test("a name is kept on leaving, and Escape brings the old one back", async () => {
  const rename = vi.fn<Door["rename"]>(async () => HOME);
  await open(fake({ rename }));
  const leave = async (value: string, key: string): Promise<void> => {
    await act(async () => {
      field().focus();
      field().value = value;
      field().dispatchEvent(new KeyboardEvent("keydown", { key, bubbles: true }));
    });
  };
  await leave("Other", "Escape");
  expect(field().value).toBe(SAVE.name);
  await leave("   ", "Enter");
  expect(field().value).toBe(SAVE.name);
  expect(rename).not.toHaveBeenCalled();
  await leave("Other", "Enter");
  expect(rename).toHaveBeenCalledWith(SAVE.id, "Other");
});

test("delete asks once, and keeping it deletes nothing", async () => {
  const remove = vi.fn<Door["delete"]>(async () => ({ ...HOME, saves: [], last: "" }));
  await open(fake({ delete: remove }));
  await press(button("Delete"));
  expect(dialog()?.textContent).toContain(SAVE.parting);
  await press(button("Keep it"));
  expect(dialog()).toBeNull();
  expect(remove).not.toHaveBeenCalled();
  await press(button("Delete"));
  await press(dialog()?.querySelectorAll("button")[1] ?? document.body);
  expect(remove).toHaveBeenCalledWith(SAVE.id);
  expect(document.querySelectorAll(".row")).toHaveLength(0);
});

test("an export goes to the clipboard and into a file", async () => {
  const copy = vi.fn<Door["copy"]>(async () => undefined);
  const exportFile = vi.fn<Door["exportFile"]>(async () => ({ ...HOME, said: "Written." }));
  await open(fake({ copy, exportFile }));
  await press(button("Export"));
  expect(copy).toHaveBeenCalledWith("CRUCIBLE2:abc");
  expect(exportFile).toHaveBeenCalledWith(SAVE.id);
  expect(said()).toMatch(/Written\..*clipboard/);
});

test("an export says when the clipboard takes nothing, and why a save cannot be exported", async () => {
  await open(fake({ copy: () => Promise.reject(new Error("no")) }));
  await press(button("Export"));
  expect(said()).toContain("could not");
  const exportFile = vi.fn<Door["exportFile"]>();
  await open(fake({ exportText: async () => ({ text: "", said: "Cannot be read." }), exportFile }));
  await press(button("Export"));
  expect(said()).toBe("Cannot be read.");
  expect(exportFile).not.toHaveBeenCalled();
});

test("a pasted text is imported, and stays when it is refused", async () => {
  const answers: Home[] = [
    { ...HOME, said: "That is not a save." },
    { ...HOME, added: true },
  ];
  const importText = vi.fn<Door["importText"]>(async () => answers.shift() ?? HOME);
  await open(fake({ importText }));
  expect(button("Import").getAttribute("aria-disabled")).toBe("true");
  await write("something");
  await press(button("Import"));
  expect(importText).toHaveBeenCalledWith("something");
  expect(said()).toBe("That is not a save.");
  expect(box().value).toBe("something");
  await press(button("Import"));
  expect(box().value).toBe("");
});

test("a dropped file is imported, and the window never opens it", async () => {
  const importText = vi.fn<Door["importText"]>(async () => HOME);
  await open(fake({ importText }));
  expect((await drop("dragover", [])).defaultPrevented).toBe(true);
  expect((await drop("drop", [new File(["CRUCIBLE2:abc"], "a.crucible")])).defaultPrevented).toBe(true);
  await vi.waitFor(() => expect(importText).toHaveBeenCalledWith("CRUCIBLE2:abc"));
  await drop("drop", []);
  // A dragged piece of text is left to the box.
  expect((await drop("dragover", [], ["text/plain"])).defaultPrevented).toBe(false);
  expect((await drop("drop", [], ["text/plain"])).defaultPrevented).toBe(false);
  expect(importText).toHaveBeenCalledTimes(1);
});

test("a file is chosen, and Exit closes the window", async () => {
  const importFile = vi.fn<Door["importFile"]>(async () => ({ ...HOME, said: "Added." }));
  const exit = vi.fn<Door["exit"]>(async () => undefined);
  await open(fake({ importFile, exit }));
  await press(button("Choose a file"));
  expect(said()).toBe("Added.");
  await press(button("Exit"));
  expect(exit).toHaveBeenCalledTimes(1);
});

test.each([
  ["Exit", "exit"],
  ["Export", "exportText"],
  ["New game", "civs"],
] as const)("when %s fails, the page says why", async (label, call) => {
  await open(fake({ [call]: () => Promise.reject(new Error("The core is gone.")) }));
  await press(button(label));
  expect(document.body.textContent).toContain("The core is gone.");
});

const tiles = (): string[] => [...document.querySelectorAll(".tile")].map((each) => each.textContent);

test("New game shows the civilisations, and Lock in starts one and goes to the table", async () => {
  const newGame = vi.fn<Door["newGame"]>(async () => ({ ...HOME, opened: true }));
  await open(fake({ newGame }));
  await press(button("New game"));
  expect(tiles()).toHaveLength(CHOICE.civs.length);
  expect(button("Lock in").textContent).toContain("Britons");
  await press(document.querySelectorAll<HTMLElement>(".tile")[1] ?? document.body);
  expect(document.querySelectorAll('.tile[aria-pressed="true"]')).toHaveLength(1);
  expect(document.body.textContent).toContain("Nothing at all");
  expect(newGame).not.toHaveBeenCalled();
  await press(button("Lock in"));
  expect(newGame).toHaveBeenCalledWith("Nobodies");
  expect(document.body.textContent).toContain("Nobody to fight.");
});

test("Lock in pressed twice makes one save, and Saves leads back without one", async () => {
  const newGame = vi.fn<Door["newGame"]>(() => new Promise<Home>(() => undefined));
  await open(fake({ newGame }));
  await press(button("New game"));
  await press(button("Saves"));
  expect(tiles()).toHaveLength(0);
  expect(newGame).not.toHaveBeenCalled();
  await press(button("New game"));
  await press(button("Lock in"));
  await press(button("Lock in"));
  expect(newGame).toHaveBeenCalledTimes(1);
});

test("a save that could not be made is told on the saves page", async () => {
  await open(fake({ newGame: async () => ({ ...HOME, said: "Disk full." }) }));
  await press(button("New game"));
  await press(button("Lock in"));
  expect(said()).toBe("Disk full.");
});

test("the door asks the core under the names of the window, and copies", async () => {
  const api = {
    home: vi.fn<() => Promise<Home>>(async () => HOME),
    civs: async () => CHOICE,
    new_game: vi.fn<(civ: string) => Promise<Home>>(async () => HOME),
    open: async () => HOME,
    rename: async () => HOME,
    delete: async () => HOME,
    export_text: async () => ({ text: "t", said: "" }),
    export_file: async () => HOME,
    import_text: async () => HOME,
    import_file: async () => HOME,
    exit: vi.fn<() => Promise<void>>(async () => undefined),
  };
  Object.assign(window, { pywebview: { api } });
  const written = vi.spyOn(navigator.clipboard, "writeText").mockResolvedValue();
  const door = openDoor();
  const all = [door.home(), door.newGame("Britons"), door.open("a"), door.rename("a", "b"), door.delete("a")];
  await expect(Promise.all([...all, door.exportFile("a"), door.importText("t"), door.importFile()])).resolves.toEqual(
    Array(8).fill(HOME),
  );
  await expect(door.exportText("a")).resolves.toEqual({ text: "t", said: "" });
  await expect(door.civs()).resolves.toEqual(CHOICE);
  expect(api.new_game).toHaveBeenCalledWith("Britons");
  await door.copy("t");
  await door.exit();
  expect(written).toHaveBeenCalledWith("t");
  expect(api.exit).toHaveBeenCalledTimes(1);
  await open(fake());
});
