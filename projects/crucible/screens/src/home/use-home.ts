/* What the home page holds: the saves, and what the last action had to say. */
import { useCallback, useEffect, useState } from "react";
import type { Door } from "../door.ts";
import type { Home } from "../values.ts";

export interface Saves {
  home: Home | null;
  /** What the last action says, or nothing. */
  said: string;
  refresh: () => void;
  /** True when the new save was opened. */
  newGame: (civ: string) => Promise<boolean>;
  open: (id: string) => void;
  rename: (id: string, name: string) => void;
  remove: (id: string) => void;
  exportSave: (id: string) => void;
  /** True when a save was added. */
  importText: (text: string) => Promise<boolean>;
  importFile: () => void;
  exit: () => void;
}

const why = (error: unknown): string => (error instanceof Error ? error.message : String(error));

export function useHome(door: Door, onOpen: () => void): Saves {
  const [home, setHome] = useState<Home | null>(null);
  const [said, setSaid] = useState("");

  const take = useCallback(
    (asked: Promise<Home>, more = ""): Promise<Home | null> =>
      asked.then(
        (next) => {
          setHome(next);
          setSaid([next.said, more].filter((words) => words !== "").join(" "));
          if (next.opened) {
            onOpen();
          }
          return next;
        },
        (error: unknown) => {
          setSaid(why(error));
          return null;
        },
      ),
    [onOpen],
  );
  useEffect(() => {
    void take(door.home());
  }, [door, take]);

  // The text goes on the clipboard at once, while the press is still fresh. The dialog for the file comes after it.
  const exportSave = async (id: string): Promise<void> => {
    const made = await door.exportText(id);
    if (made.text === "") {
      setSaid(made.said);
      return;
    }
    const copied = await door.copy(made.text).then(
      () => "The text is on the clipboard too.",
      () => "The text could not be put on the clipboard.",
    );
    await take(door.exportFile(id), copied);
  };

  return {
    home,
    said,
    refresh: () => void take(door.home()),
    newGame: (civ) => take(door.newGame(civ)).then((next) => next?.opened === true),
    open: (id) => void take(door.open(id)),
    rename: (id, name) => void take(door.rename(id, name)),
    remove: (id) => void take(door.delete(id)),
    exportSave: (id) => void exportSave(id).catch((error: unknown) => setSaid(why(error))),
    importText: (text) => take(door.importText(text)).then((next) => next?.added === true),
    importFile: () => void take(door.importFile()),
    exit: () => void door.exit().catch((error: unknown) => setSaid(why(error))),
  };
}
