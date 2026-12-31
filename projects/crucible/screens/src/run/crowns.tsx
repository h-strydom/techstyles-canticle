/* The Crown upgrades of a run that can be used now: first which one, then on what. */
import { Button, Dialog } from "interface";
import { type ReactNode, useState } from "react";
import type { RunPage } from "../values.ts";
import type { Run } from "./use-run.ts";

export function Crowns({ page, run }: { page: RunPage; run: Run }): ReactNode {
  const [open, setOpen] = useState(false);
  const [picked, setPicked] = useState("");
  if (page.crown.length === 0) {
    return null;
  }
  const one = page.crown.find((each) => each.id === picked);
  const close = (): void => {
    setOpen(false);
    setPicked("");
  };
  return (
    <>
      <Button label="Crown upgrades" look="quiet" onPress={() => setOpen(true)} />
      {open ? (
        <Dialog
          title={one?.name ?? "Crown upgrades"}
          onClose={close}
          actions={<Button label="Close" onPress={close} />}
        >
          <div className="run-crowns">
            {one === undefined
              ? page.crown.map((each) => (
                  <Button
                    key={each.id}
                    label={each.left > 0 ? `${each.name} (${each.left})` : each.name}
                    look="quiet"
                    onPress={() => setPicked(each.id)}
                  />
                ))
              : one.choices.map((choice) => (
                  <Button
                    key={choice.id}
                    label={choice.text}
                    look="quiet"
                    onPress={() => {
                      run.crown(one.id, choice.id);
                      close();
                    }}
                  />
                ))}
          </div>
        </Dialog>
      ) : null}
    </>
  );
}
