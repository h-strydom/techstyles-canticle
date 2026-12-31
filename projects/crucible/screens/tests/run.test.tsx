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
  expect(pick).toHaveBeenCalledWith(1, 1);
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
