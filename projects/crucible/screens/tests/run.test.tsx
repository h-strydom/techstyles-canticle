// @vitest-environment happy-dom
import { act } from "react";
import { expect, test, vi } from "vitest";
import { openDoor, type RunDoor } from "../src/door.ts";
import { boonArt } from "../src/run/art.ts";
import { RunScreen } from "../src/run/run.tsx";
import type { RunPage } from "../src/values.ts";
import { button, dialog, press, until } from "./drive.ts";
import { show } from "./page.ts";
import { match, PAGE, runDoor } from "./run-door.ts";

async function open(door: RunDoor, prepare: () => void = () => undefined): Promise<string> {
  await act(async () => void show(<RunScreen door={door} prepare={prepare} />));
  await until(() => !document.body.textContent.includes("Rolling the run"));
  return document.body.textContent;
}

const WILD: RunPage = {
  ...PAGE,
  stage: 1,
  offer_title: "Battle I is won: pick a boon",
  offer_note: "It stays with you until the run ends.",
  offer: [
    { name: "Long Eye", gives: "Your archers have more range", costs: "", wild: false, art: "store/gold" },
    { name: "Giants", gives: "Huge units", costs: "Half as many", wild: true, art: "store/food" },
    { name: "Fallow Fields", gives: "Cheaper farms", costs: "", wild: false, art: "store/farm" },
  ],
};

test("the page shows the theme, five battles and the one that is next", async () => {
  const page = await open(runDoor());
  for (const said of ["The Horde", "Area damage", "The Warlord", "After II", "Start the run", "I · Map I"]) {
    expect(page).toContain(said);
  }
  expect(document.querySelectorAll(".stage-card")).toHaveLength(5);
  await press(button("III"));
  expect(document.body.textContent).toContain("III · Map III");
});

test("a wild boon looks different and says what it takes, and a pick names the stage", async () => {
  const pick = vi.fn<RunDoor["pick"]>(async () => PAGE);
  await open(runDoor(WILD, { pick }));
  const wild = button("Giants");
  expect(wild.className).toContain("dark");
  expect(wild.querySelector(".boon-costs")?.textContent).toBe("Half as many");
  await press(wild);
  expect(pick).toHaveBeenCalledWith(0, 1);
  await until(() => dialog() === null);
});

test("the end of a run has to be answered, and then the page is asked for again", async () => {
  const page = vi.fn<RunDoor["page"]>(async () => PAGE);
  const seen = vi.fn<RunDoor["seen"]>(async () => match("none"));
  const lost = async (): Promise<ReturnType<typeof match>> => match("lost", { title: "The run is lost" });
  await open(runDoor(PAGE, { page, seen, play: lost }));
  await press(button("Start the run"));
  await until(() => dialog() !== null);
  expect(dialog()?.textContent).toContain("The run is lost");
  await press(button("Continue"));
  await until(() => page.mock.calls.length === 3);
  expect(seen).toHaveBeenCalledTimes(1);
  expect(dialog()).toBeNull();
});

test("one of the items of a won run is picked", async () => {
  const claim = vi.fn<RunDoor["claim"]>(async () => PAGE);
  await open(runDoor({ ...PAGE, theme: null, battles: [], said: "No run is waiting.", prizes: 2 }, { claim }));
  expect(document.body.textContent).toContain("No run is waiting.");
  await press(button("Item 2"));
  expect(claim).toHaveBeenCalledWith(1);
});

test("a battle without a result can be given as lost, and sample data pretends one", async () => {
  const takeLoss = vi.fn<RunDoor["takeLoss"]>(async () => match("lost", { title: "The run is lost" }));
  const pretend = vi.fn<RunDoor["pretend"]>(async () => match("void", { sample: true, title: "No result" }));
  const waiting = async (): Promise<ReturnType<typeof match>> => match("waiting", { sample: true, watch: true });
  await open(runDoor(PAGE, { match: waiting, pretend, takeLoss }));
  await press(button("No result"));
  await until(() => dialog()?.textContent.includes("Take it as a loss") === true);
  await press(button("Take it as a loss"));
  expect(takeLoss).toHaveBeenCalledTimes(1);
});

test("a boon whose picture is missing shows another, never an empty frame", () => {
  expect(boonArt("boons/nothing_of_that_name")).not.toBe("");
});

test("before the run starts it leads to what can be made ready, and after that no more", async () => {
  const prepare = vi.fn<() => void>();
  await open(runDoor(), prepare);
  await press(button("Prepare"));
  expect(prepare).toHaveBeenCalledTimes(1);
  expect(await open(runDoor({ ...PAGE, fixed: true }))).not.toContain("Prepare");
});

test("a battle that was paid tells the menu, which counts the feats that wait", async () => {
  const paid = vi.fn<() => void>();
  const lost = async (): Promise<ReturnType<typeof match>> => match("lost", { title: "The run is lost" });
  const door = runDoor(PAGE, { play: lost });
  await act(async () => void show(<RunScreen door={door} prepare={() => undefined} onPaid={paid} />));
  await until(() => !document.body.textContent.includes("Rolling the run"));
  await press(button("Start the run"));
  await until(() => dialog() !== null);
  expect(paid).not.toHaveBeenCalled();
  await press(button("Continue"));
  await until(() => paid.mock.calls.length === 1);
});

const wait = (time: number): Promise<unknown> => act(() => vi.advanceTimersByTimeAsync(time));
const under = (state: "waiting" | "void"): ReturnType<typeof match> => match(state, { title: state, watch: true });

test("a battle that is out is asked about although its dialog is closed, and although one call fails", async () => {
  vi.useFakeTimers();
  try {
    const asked = vi
      .fn<RunDoor["match"]>(async () => under("waiting"))
      .mockResolvedValueOnce(under("waiting"))
      .mockRejectedValueOnce(new Error("The game holds the file."))
      .mockResolvedValueOnce(under("waiting"))
      .mockResolvedValue(match("won", { title: "The run is won" }));
    await act(async () => void show(<RunScreen door={runDoor(PAGE, { match: asked })} prepare={() => undefined} />));
    await wait(10);
    await press(button("Back to the run"));
    expect(dialog()).toBeNull();
    for (let turn = 0; turn < 4; turn += 1) {
      await wait(5100);
    }
    expect(dialog()?.textContent).toContain("The run is won");
  } finally {
    vi.useRealTimers();
  }
});

test("a battle without a result is loaded again by a call of its own", async () => {
  const again = vi.fn<RunDoor["again"]>(async () => under("waiting"));
  await open(runDoor(PAGE, { match: async () => under("void"), again }));
  await press(button("Load it again"));
  expect(again).toHaveBeenCalledTimes(1);
});

test("a battle that waits for the game can be given up", async () => {
  const drop = vi.fn<RunDoor["drop"]>(async () => match("none"));
  await open(runDoor(PAGE, { match: async () => under("waiting"), drop }));
  await press(button("Give up on this battle"));
  expect(drop).toHaveBeenCalledTimes(1);
});

test("a pick names its offer, and no second one is sent while it is under way", async () => {
  const pick = vi.fn<RunDoor["pick"]>(() => new Promise<RunPage>(() => undefined));
  await open(runDoor({ ...WILD, offer_number: 4 }, { pick }));
  await press(button("Giants"));
  await press(button("Long Eye"));
  expect(pick).toHaveBeenCalledTimes(1);
  expect(pick).toHaveBeenCalledWith(4, 1);
});

test("when the first question on opening the page gets no answer, it is asked again", async () => {
  vi.useFakeTimers();
  try {
    const asked = vi
      .fn<RunDoor["match"]>(async () => under("waiting"))
      .mockRejectedValueOnce(new Error("The game holds the file."));
    await act(async () => void show(<RunScreen door={runDoor(PAGE, { match: asked })} prepare={() => undefined} />));
    for (let turn = 0; turn < 2; turn += 1) {
      await wait(5100);
    }
    expect(dialog()).not.toBeNull();
  } finally {
    vi.useRealTimers();
  }
});

test("a Crown upgrade of the run is used on what is picked in its dialog", async () => {
  const crown = vi.fn<RunDoor["crown"]>(async () => PAGE);
  const choices = [{ id: "III", text: "Battle III" }];
  await open(runDoor({ ...PAGE, crown: [{ id: "swaps", name: "Change of Route", left: 2, choices }] }, { crown }));
  await press(button("Crown upgrades"));
  await press(button("Change of Route (2)"));
  await press(button("Battle III"));
  expect(crown).toHaveBeenCalledWith("swaps", "III");
  expect(dialog()).toBeNull();
});

test("a run without Crown upgrades has no button for them", async () => {
  expect(await open(runDoor())).not.toContain("Crown upgrades");
});

test("an upgrade with nothing more to use has no number", async () => {
  const choices = [{ id: "III", text: "Battle III" }];
  const placed = { id: "all_in", name: "All In on Battle II", left: 0, choices };
  await open(runDoor({ ...PAGE, crown: [placed] }));
  await press(button("Crown upgrades"));
  expect(button("All In on Battle II").textContent).toBe("All In on Battle II");
});

/* The real door over a made-up core, so that each press is seen to reach the call that it means. */
function core(page: RunPage, matches: Record<string, ReturnType<typeof match>>): string[] {
  const asked: string[] = [];
  const answer =
    (name: string) =>
    async (...given: unknown[]): Promise<unknown> => {
      asked.push([name, ...given].join(" "));
      return name.startsWith("run_page") || !(name in matches) ? page : matches[name];
    };
  const names = ["run_page", "run_difficulty", "run_pick", "run_crown", "run_claim", "run_play", "run_match"];
  const more = ["run_seen", "run_drop", "run_again", "run_take_loss", "run_pretend"];
  const api = Object.fromEntries([...names, ...more, "home"].map((name) => [name, answer(name)]));
  Object.assign(window, { pywebview: { api } });
  return asked;
}

test("what the player does on the page of a run reaches the core", async () => {
  const offered: RunPage = {
    ...WILD,
    offer: [],
    crown: [{ id: "swaps", name: "Route", left: 1, choices: [{ id: "III", text: "Battle III" }] }],
  };
  const asked = core(offered, { run_match: match("none"), run_play: under("void"), run_again: match("none") });
  await open(openDoor().run);
  await press(button("Lower"));
  await press(button("Crown upgrades"));
  await press(button("Route (1)"));
  await press(button("Battle III"));
  await press(button("Start the run"));
  await until(() => dialog() !== null);
  await press(button("Load it again"));
  await until(() => asked.includes("run_again"));
  for (const said of ["run_page", "run_difficulty 0", "run_crown swaps III", "run_play", "run_again"]) {
    expect(asked).toContain(said);
  }
});

test("a pick, an item, a battle given up and a loss taken reach the core", async () => {
  let asked = core(WILD, { run_match: match("none") });
  await open(openDoor().run);
  await press(button("Giants"));
  expect(asked).toContain("run_pick 0 1");
  asked = core({ ...PAGE, prizes: 1 }, { run_match: match("none") });
  await open(openDoor().run);
  await press(button("Item 1"));
  expect(asked).toContain("run_claim 0");

  const sample = match("void", { sample: true, title: "No result" });
  asked = core(PAGE, { run_match: sample, run_pretend: sample, run_take_loss: match("lost"), run_seen: match("none") });
  await open(openDoor().run);
  await until(() => dialog() !== null);
  await press(button("You won"));
  await press(button("Take it as a loss"));
  await until(() => dialog()?.textContent.includes("Continue") === true);
  await press(button("Continue"));
  await until(() => asked.includes("run_seen"));
  expect(asked).toEqual(expect.arrayContaining(["run_pretend won", "run_take_loss", "run_seen"]));
  asked = core(PAGE, { run_match: under("waiting"), run_drop: match("none") });
  await open(openDoor().run);
  await until(() => dialog() !== null);
  await press(button("Give up on this battle"));
  expect(asked).toContain("run_drop");
});

test("an error from the program is shown, and closing it leaves the page", async () => {
  const difficulty = async (): Promise<RunPage> => {
    throw new Error("Your save could not be written");
  };
  await open(runDoor(PAGE, { difficulty }));
  await press(button("Lower"));
  await until(() => dialog() !== null);
  expect(dialog()?.textContent).toContain("Your save could not be written");
  await press(button("Close"));
  expect(dialog()).toBeNull();
  expect(document.body.textContent).toContain("The Horde");
});

test("a run under way says what it holds, what is fixed and what the core has to say", async () => {
  const [wild, common] = [WILD.offer[1], WILD.offer[0]];
  if (wild === undefined || common === undefined || PAGE.theme === null) {
    throw new Error("The page of the test is not whole.");
  }
  const theme = { ...PAGE.theme, always: [] };
  const held = [common, wild];
  const page = await open(runDoor({ ...PAGE, theme, held, fixed: true, sample: true, said: "A map was rolled anew." }));
  for (const said of ["Difficulty: Hard", "A map was rolled anew.", "Sample data", "Long Eye", "Giants"]) {
    expect(page).toContain(said);
  }
  expect(page).not.toContain("In all five");
  expect(document.querySelectorAll(".boon-held.wild")).toHaveLength(1);
});

test("a result says what it paid and why, and a second press does not write the battle again", async () => {
  const lines = ["The Goths fell first."];
  const paid = [{ kind: "crown" as const, amount: 3, name: "Crowns" }];
  await open(runDoor(PAGE, { match: async () => match("won", { title: "Won", lines, paid }) }));
  await until(() => dialog() !== null);
  expect(dialog()?.textContent).toContain("The Goths fell first.");

  const again = vi.fn<RunDoor["again"]>(() => new Promise(() => undefined));
  await open(runDoor(PAGE, { match: async () => under("void"), again }));
  await press(button("Load it again"));
  await press(button("Load it again"));
  expect(again).toHaveBeenCalledTimes(1);
});

test("a double click on a boon picks once", async () => {
  const pick = vi.fn<RunDoor["pick"]>(() => new Promise(() => undefined));
  await open(runDoor(WILD, { pick }));
  const wild = button("Giants");
  await act(async () => {
    wild.click();
    wild.click();
  });
  expect(pick).toHaveBeenCalledTimes(1);
});
