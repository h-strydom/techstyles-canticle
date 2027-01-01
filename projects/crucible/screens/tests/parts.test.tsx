// @vitest-environment happy-dom
/* Small parts of the pages: what each shows when there is something to show, and when there is not. */
import { expect, test } from "vitest";
import { Goals } from "../src/feats/goals.tsx";
import { RollSign } from "../src/parts/roll.tsx";
import { Column } from "../src/run/column.tsx";
import type { GoalCard } from "../src/values.ts";
import { show } from "./drive.ts";
import { PAGE } from "./run-door.ts";

test("a sign of the map shows its picture when there is one, and says its words either way", async () => {
  await show(<RollSign words="High gold" medal={3} art="gold.webp" />);
  expect(document.querySelector(".roll-sign img")).not.toBeNull();
  await show(<RollSign words="Ponds" medal={0} />);
  expect(document.querySelector(".roll-sign img")).toBeNull();
  expect(document.querySelector("[aria-label='Ponds']")).not.toBeNull();
});

test("a battle of a run that is won is marked as won", async () => {
  const [battle] = PAGE.battles;
  if (battle === undefined) {
    throw new Error("The page of the test has no battle.");
  }
  await show(<Column battle={{ ...battle, won: true }} picked={false} onPick={() => undefined} />);
  expect(document.querySelector(".stage-card.won")).not.toBeNull();
});

test("an achievement without a picture keeps its place and its words", async () => {
  const goal: GoalCard = {
    name: "Odd",
    art: "nothing/here",
    tier: 0,
    text: "Do it",
    buff: "+1",
    done: false,
    waits: false,
  };
  await show(<Goals goals={[goal]} />);
  expect(document.body.textContent).toContain("Do it");
  expect(document.querySelector(".goals img")).toBeNull();
});
