import { type ReactNode, useState } from "react";
import { Button, Dialog, Frame, Heading, type MenuEntry, NameField, Row, Rows } from "interface";
import { ArtNotice } from "../art-notice.tsx";
import { civArt } from "../melee/art.ts";
import { Purse, Shield } from "../parts/index.ts";
import type { SaveLine } from "../values.ts";
import { Import } from "./import.tsx";
import type { Saves } from "./use-home.ts";
import "./saves.css";

const ANSWERS = ["Keep it", "Delete"];

const current = (): void => undefined;

function menu(saves: Saves): MenuEntry[] {
  const last = saves.home?.last ?? "";
  const onward: MenuEntry[] = last === "" ? [] : [{ label: "Continue", onOpen: () => saves.open(last) }];
  return [
    ...onward,
    { label: "New game", onOpen: saves.newGame },
    { label: "Saves", current: true, onOpen: current },
    { label: "How it works", unavailable: "Not written yet." },
  ];
}

/* The buttons of one row. A file that cannot be read can only be deleted. */
function Actions({ save, saves, onDelete }: { save: SaveLine; saves: Saves; onDelete: () => void }): ReactNode {
  const broken = save.problem !== "";
  return (
    <>
      {broken ? (
        <Button label="Play" unavailable={save.problem} />
      ) : (
        <Button label="Play" onPress={() => saves.open(save.id)} />
      )}
      {broken ? (
        <Button look="quiet" label="Export" unavailable={save.problem} />
      ) : (
        <Button
          look="quiet"
          label="Export"
          hint="Saves a file, and copies the save as text"
          onPress={() => saves.exportSave(save.id)}
        />
      )}
      <Button look="quiet" label="Delete" onPress={onDelete} />
    </>
  );
}

function SaveRow({ save, saves, onDelete }: { save: SaveLine; saves: Saves; onDelete: () => void }): ReactNode {
  const broken = save.problem !== "";
  return (
    <Row
      marked={save.id === saves.home?.last}
      picture={<Shield civilisation={broken ? "?" : save.civ} art={civArt(save.art)} size="large" />}
      name={
        broken ? (
          <b className="save-unread">{save.name}</b>
        ) : (
          <NameField
            label={`Name of the save ${save.name}`}
            name={save.name}
            onName={(name) => saves.rename(save.id, name)}
          />
        )
      }
      about={save.about}
      figures={broken ? null : <Purse glory={save.glory} shards={save.shards} crowns={save.crowns} />}
      actions={<Actions save={save} saves={saves} onDelete={onDelete} />}
    />
  );
}

/* Asked once. The file stays a while in the recycle folder. */
function Parting({
  save,
  onClose,
  onDelete,
}: {
  save: SaveLine;
  onClose: () => void;
  onDelete: () => void;
}): ReactNode {
  return (
    <Dialog
      title={`Delete ${save.name}?`}
      onClose={onClose}
      actions={
        <>
          <Button look="quiet" label="Keep it" sizedFor={ANSWERS} onPress={onClose} />
          <Button label="Delete" sizedFor={ANSWERS} onPress={onDelete} />
        </>
      }
    >
      <p>{save.parting}</p>
    </Dialog>
  );
}

/** The home page: every save, and the way to add one. */
export function SavesPage({ saves }: { saves: Saves }): ReactNode {
  const [going, setGoing] = useState<SaveLine | null>(null);
  const all = saves.home?.saves;
  const close = (): void => setGoing(null);
  return (
    <Frame
      title="Crucible"
      note="for Age of Empires II"
      entries={menu(saves)}
      last={{ label: "Exit", onOpen: saves.exit }}
      foot={
        <>
          {saves.home?.sample === true ? <p>Sample data: nothing here was seen in the game.</p> : null}
          <ArtNotice />
        </>
      }
    >
      <Heading title="Saves" about="Each one is a game of its own." />
      <div className="saves-scroll">
        {all === undefined || all.length > 0 ? null : <p>No save yet. New game starts one.</p>}
        <Rows label="Saves">
          {all?.map((save) => (
            <SaveRow key={save.id} save={save} saves={saves} onDelete={() => setGoing(save)} />
          ))}
        </Rows>
        <div className="saves-import">
          <Import saves={saves} />
        </div>
      </div>
      {going === null ? null : (
        <Parting
          save={going}
          onClose={close}
          onDelete={() => {
            saves.remove(going.id);
            close();
          }}
        />
      )}
    </Frame>
  );
}
