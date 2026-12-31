// @vitest-environment happy-dom
import { act } from "react";
import { expect, test, vi } from "vitest";
import type { RunDoor } from "../src/door.ts";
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
      await wait(1100);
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
      await wait(1100);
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
