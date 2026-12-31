/* Which of your civilisations goes into battle, picked on the grid of all of them. */
import { type ReactNode, useEffect, useState } from "react";
import type { Door } from "../door.ts";
import type { YourCivs } from "../values.ts";
import { CivPick } from "./civ-pick.tsx";
import "./your-civs.css";
import "./civ-grid.css";

const PLAY = { heading: "Choose your civilisation", action: "Play" };

const words = (error: unknown): string => (error instanceof Error ? error.message : String(error));

export function PlayPick({ door, back }: { door: Door; back: () => void }): ReactNode {
  const [yours, setYours] = useState<YourCivs | null>(null);
  const [told, tell] = useState("");
  useEffect(() => void door.yourCivs().then(setYours, (error: unknown) => tell(words(error))), [door]);
  const play = (civ: string): void => void door.playAs(civ).then(back, (error: unknown) => tell(words(error)));
  return (
    <>
      <output>{told}</output>
      {yours === null ? null : <CivPick yours={yours} asked={PLAY} onPick={play} onBack={back} />}
    </>
  );
}
