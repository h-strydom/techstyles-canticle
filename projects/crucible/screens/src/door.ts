/* The only way from the screens to the core. What the window offers is `Table` in window.py. */
import type { Check } from "./shape.ts";
import {
  type Choice,
  type Export,
  type Glory,
  type History,
  type Home,
  isChoice,
  isExport,
  isGlory,
  isHistory,
  isHome,
  isMatch,
  isOptions,
  isScreen,
  isShop,
  isYourCivs,
  type Match,
  type Option,
  type Pretended,
  type Screen,
  type Shop,
  type YourCivs,
} from "./values.ts";

type Call = (...given: (string | number)[]) => Promise<unknown>;

declare global {
  interface Window {
    pywebview?: { api: Partial<Record<string, Call>> };
  }
}

export interface Door {
  home: () => Promise<Home>;
  civs: () => Promise<Choice>;
  newGame: (civ: string) => Promise<Home>;
  open: (id: string) => Promise<Home>;
  rename: (id: string, name: string) => Promise<Home>;
  delete: (id: string) => Promise<Home>;
  exportText: (id: string) => Promise<Export>;
  exportFile: (id: string) => Promise<Home>;
  importText: (text: string) => Promise<Home>;
  importFile: () => Promise<Home>;
  copy: (text: string) => Promise<void>;
  exit: () => Promise<void>;
  store: () => Promise<Shop>;
  unlock: (civ: string) => Promise<Shop>;
  gloryStore: () => Promise<Glory>;
  buyUpgrade: (id: string) => Promise<Glory>;
  opened: (...entries: string[]) => Promise<Screen>;
  screen: () => Promise<Screen>;
  history: () => Promise<History>;
  roll: () => Promise<Screen>;
  back: () => Promise<Screen>;
  difficulty: (at: number) => Promise<Screen>;
  play: () => Promise<Match>;
  match: () => Promise<Match>;
  pretend: (outcome: Pretended) => Promise<Match>;
  seen: () => Promise<Match>;
  replay: () => Promise<Match>;
  drop: () => Promise<Match>;
  again: () => Promise<Match>;
  takeLoss: () => Promise<Match>;
  yourCivs: () => Promise<YourCivs>;
  chooseCiv: (civ: string) => Promise<YourCivs>;
  playAs: (civ: string) => Promise<Screen>;
  options: (place: string) => Promise<readonly Option[]>;
  swap: (place: string, key: string) => Promise<YourCivs>;
  setAge: (place: string, age: string) => Promise<YourCivs>;
  improve: (place: string) => Promise<YourCivs>;
}

/* What goes wrong in the page itself is written into the log of the core. At most so many of one start. */
const MOST_FAULTS = 50;

export function reportFaults(): void {
  let told = 0;
  function tell(message: string, where: string, trace: unknown): void {
    if (told < MOST_FAULTS) {
      told += 1;
      void window.pywebview?.api["page_error"]?.(message, where, typeof trace === "string" ? trace : "");
    }
  }
  window.addEventListener("error", (found) => {
    tell(found.message, `${found.filename}:${found.lineno}`, found.error instanceof Error ? found.error.stack : "");
  });
  window.addEventListener("unhandledrejection", (found) => {
    const reason: unknown = found.reason;
    tell(String(reason), "a promise", reason instanceof Error ? reason.stack : "");
  });
}

/* pywebview puts its calls into the page a moment after it is loaded, and then says so. */
function ready(): Promise<void> {
  return new Promise((done) => {
    if (window.pywebview?.api["home"] === undefined) {
      window.addEventListener("pywebviewready", () => done(), { once: true });
    } else {
      done();
    }
  });
}

export function openDoor(): Door {
  // One call after the other: the answers then arrive in the order of what the player did.
  let last: Promise<unknown> = Promise.resolve();
  function ask<T>(name: string, check: Check<T>, ...given: (string | number)[]): Promise<T> {
    const reply = last.then(async () => {
      await ready();
      const value = await window.pywebview?.api[name]?.(...given);
      if (!check(value)) {
        throw new Error(`The core gave no answer to "${name}" that the screen understands.`);
      }
      return value;
    });
    last = reply.catch(() => undefined);
    return reply;
  }
  return {
    home: () => ask("home", isHome),
    civs: () => ask("civs", isChoice),
    newGame: (civ) => ask("new_game", isHome, civ),
    open: (id) => ask("open", isHome, id),
    rename: (id, name) => ask("rename", isHome, id, name),
    delete: (id) => ask("delete", isHome, id),
    exportText: (id) => ask("export_text", isExport, id),
    exportFile: (id) => ask("export_file", isHome, id),
    importText: (text) => ask("import_text", isHome, text),
    importFile: () => ask("import_file", isHome),
    copy: (text) => navigator.clipboard.writeText(text),
    exit: async () => {
      await ready();
      await window.pywebview?.api["exit"]?.();
    },
    store: () => ask("store", isShop),
    unlock: (civ) => ask("unlock", isShop, civ),
    gloryStore: () => ask("glory_store", isGlory),
    buyUpgrade: (id) => ask("buy_upgrade", isGlory, id),
    opened: (...entries) => ask("opened", isScreen, ...entries),
    screen: () => ask("screen", isScreen),
    history: () => ask("history", isHistory),
    roll: () => ask("roll", isScreen),
    back: () => ask("back", isScreen),
    difficulty: (at) => ask("difficulty", isScreen, at),
    play: () => ask("play", isMatch),
    match: () => ask("match", isMatch),
    pretend: (outcome) => ask("pretend", isMatch, outcome),
    seen: () => ask("seen", isMatch),
    replay: () => ask("replay", isMatch),
    drop: () => ask("drop", isMatch),
    again: () => ask("again", isMatch),
    takeLoss: () => ask("take_loss", isMatch),
    yourCivs: () => ask("your_civs", isYourCivs),
    chooseCiv: (civ) => ask("choose_civ", isYourCivs, civ),
    playAs: (civ) => ask("play_as", isScreen, civ),
    options: async (place) => (await ask("options", isOptions, place)).options,
    swap: (place, key) => ask("swap", isYourCivs, place, key),
    setAge: (place, age) => ask("set_age", isYourCivs, place, age),
    improve: (place) => ask("improve", isYourCivs, place),
  };
}
