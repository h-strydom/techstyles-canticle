/* The only way from the screens to the core. What the window offers is `Table` in window.py. */
import type { Check } from "./shape.ts";
import {
  isMatch,
  isOptions,
  isScreen,
  isYourCivs,
  type Match,
  type Option,
  type Pretended,
  type Screen,
  type YourCivs,
} from "./values.ts";

type Call = (...given: (string | number)[]) => Promise<unknown>;

declare global {
  interface Window {
    pywebview?: { api: Partial<Record<string, Call>> };
  }
}

export interface Door {
  screen: () => Promise<Screen>;
  roll: () => Promise<Screen>;
  back: () => Promise<Screen>;
  difficulty: (at: number) => Promise<Screen>;
  play: () => Promise<Match>;
  match: () => Promise<Match>;
  pretend: (outcome: Pretended) => Promise<Match>;
  seen: () => Promise<Match>;
  drop: () => Promise<Match>;
  again: () => Promise<Match>;
  takeLoss: () => Promise<Match>;
  yourCivs: () => Promise<YourCivs>;
  chooseCiv: (civ: string) => Promise<YourCivs>;
  options: (place: string) => Promise<readonly Option[]>;
  swap: (place: string, key: string) => Promise<YourCivs>;
  setAge: (place: string, age: string) => Promise<YourCivs>;
  improve: (place: string) => Promise<YourCivs>;
}

/* pywebview puts its calls into the page a moment after it is loaded, and then says so. */
function ready(): Promise<void> {
  return new Promise((done) => {
    if (window.pywebview?.api["screen"] === undefined) {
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
    screen: () => ask("screen", isScreen),
    roll: () => ask("roll", isScreen),
    back: () => ask("back", isScreen),
    difficulty: (at) => ask("difficulty", isScreen, at),
    play: () => ask("play", isMatch),
    match: () => ask("match", isMatch),
    pretend: (outcome) => ask("pretend", isMatch, outcome),
    seen: () => ask("seen", isMatch),
    drop: () => ask("drop", isMatch),
    again: () => ask("again", isMatch),
    takeLoss: () => ask("take_loss", isMatch),
    yourCivs: () => ask("your_civs", isYourCivs),
    chooseCiv: (civ) => ask("choose_civ", isYourCivs, civ),
    options: async (place) => (await ask("options", isOptions, place)).options,
    swap: (place, key) => ask("swap", isYourCivs, place, key),
    setAge: (place, age) => ask("set_age", isYourCivs, place, age),
    improve: (place) => ask("improve", isYourCivs, place),
  };
}
