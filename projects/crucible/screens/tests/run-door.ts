/* A run at its start, and calls that answer it, for the tests. */
import type { RunDoor } from "../src/door.ts";
import type { Match, RunBattle, RunPage } from "../src/values.ts";

function battle(numeral: string, boss = ""): RunBattle {
  return {
    numeral,
    map: `Map ${numeral}`,
    map_art: "arabia",
    goal: "Conquest",
    goal_text: "Defeat all",
    signs: [{ art: "gold-pile", words: "Low gold", arrow: "down", row: "resources", medal: 0 }],
    enemies: [{ name: "Goths", art: "goths" }],
    curses: [{ name: "War Drums", text: "Trains faster", everyone: false }],
    boss,
    won: false,
  };
}

export const PAGE: RunPage = {
  sample: false,
  said: "",
  theme: {
    name: "The Horde",
    art: "conquest",
    says: "They come in numbers.",
    always: [
      { name: "Many", text: "More of them", everyone: false },
      { name: "Few mines", text: "On every map", everyone: true },
    ],
    answers: ["Area damage"],
  },
  battles: [battle("I"), battle("II"), battle("III"), battle("IV"), battle("V", "The Warlord")],
  stage: 0,
  civ: "Britons",
  civ_art: "britons",
  difficulties: ["Easiest", "Hard"],
  difficulty: 1,
  fixed: false,
  held: [],
  slots: ["After I", "After II"],
  offer: [],
  offer_title: "",
  offer_note: "",
  offer_number: 0,
  note: "One lost battle ends the run. What you won stays.",
  action: "Start the run",
  brings_item: true,
  prizes: 0,
  crown: [],
};

export const match = (state: Match["state"], more: Partial<Match> = {}): Match => ({
  state,
  sample: false,
  title: state,
  lines: [],
  fallen: [],
  paid: [],
  wins: null,
  watch: false,
  ...more,
});

export function runDoor(page: RunPage = PAGE, more: Partial<RunDoor> = {}): RunDoor {
  const shown = async (): Promise<RunPage> => page;
  const none = async (): Promise<Match> => match("none");
  return {
    page: shown,
    difficulty: shown,
    pick: shown,
    claim: shown,
    crown: shown,
    play: none,
    match: none,
    seen: none,
    drop: none,
    again: none,
    takeLoss: none,
    pretend: none,
    ...more,
  };
}
