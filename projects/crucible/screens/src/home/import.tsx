import { type ReactNode, useCallback, useState } from "react";
import { Button, Card, PasteBox } from "interface";
import type { Saves } from "./use-home.ts";

/* A little more than the core takes, so that a file that is too large is refused there, and said. */
const MOST_READ = 1_100_000;

/** Adds a save from a pasted text or a file. Its last line says how the last action of the page went. */
export function Import({ saves }: { saves: Saves }): ReactNode {
  const [text, setText] = useState("");
  const { importText } = saves;
  const add = useCallback(
    (given: string): void => {
      void importText(given).then((added) => {
        if (added) {
          setText("");
        }
      });
    },
    [importText],
  );
  const drop = useCallback(
    (file: File): void => {
      void file.slice(0, MOST_READ).text().then(add);
    },
    [add],
  );
  return (
    <Card label="Import a save">
      <h3>Import a save</h3>
      <div className="import-line">
        <PasteBox
          label="An export as text"
          placeholder="Paste an export here, or drop its file"
          text={text}
          onText={setText}
          onFile={drop}
        />
        <Button look="quiet" label="Choose a file" onPress={saves.importFile} />
        {text.trim() === "" ? (
          <Button label="Import" unavailable="Paste an export or choose its file first" />
        ) : (
          <Button label="Import" onPress={() => add(text)} />
        )}
      </div>
      <output className={saves.said === "" ? "import-note" : "import-note said"}>
        {saves.said === "" ? "It is added to your saves. Nothing is replaced." : saves.said}
      </output>
    </Card>
  );
}
