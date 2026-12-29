import type { ReactNode } from "react";
import { Hint } from "./tip.tsx";
import "./modifier.css";

export type ModifierKind = "global" | "boon" | "curse";

const NAMES: Record<ModifierKind, string> = { global: "Global", boon: "Boon", curse: "Curse" };

type Much = "a little" | "plainly" | "a lot";
const AMOUNT: Record<Much, string> = { "a little": " a little", plainly: "", "a lot": " a lot" };

/** A Global falls on everyone. It can raise the reward, lower it or leave it. */
export type GlobalModifier = { kind: "global"; name: string; text: string; when?: string } & (
  | { raises?: Much; lowers?: never }
  | { lowers: Much; raises?: never }
);

/** A Boon is yours and can only lower the reward. A Curse is on one enemy, makes it stronger and can only raise it. */
export type ModifierProps =
  | GlobalModifier
  | { kind: "boon"; name: string; text: string; lowers?: Much }
  | { kind: "curse"; name: string; text: string; on: string; raises?: Much };

function forWhom(modifier: ModifierProps): string {
  if (modifier.kind === "boon") {
    return "For you";
  }
  if (modifier.kind === "curse") {
    return `On the ${modifier.on}. It makes this enemy stronger`;
  }
  return modifier.when === undefined ? "For everyone" : `For everyone, ${modifier.when}`;
}

function effect(modifier: ModifierProps): string[] {
  if ("raises" in modifier && modifier.raises !== undefined) {
    return [`Raises the reward${AMOUNT[modifier.raises]}`];
  }
  if ("lowers" in modifier && modifier.lowers !== undefined) {
    return [`Lowers the reward${AMOUNT[modifier.lowers]}`];
  }
  return [];
}

/* The cross on the shield and the holes of the skull take the colour of the ground, from the style sheet. */
const SIGNS: Record<ModifierKind, ReactNode> = {
  global: (
    <g fill="none" stroke="currentColor" strokeWidth="1.7">
      <circle cx="10" cy="10" r="8.2" />
      <ellipse cx="10" cy="10" rx="3.8" ry="8.2" />
      <path d="M2 10h16M3.6 5.2h12.8M3.6 14.8h12.8" strokeWidth="1.3" />
    </g>
  ),
  boon: (
    <>
      <path fill="currentColor" d="M10 1.5 17.5 4v5.5C17.5 14 14.5 17 10 18.7 5.5 17 2.5 14 2.5 9.5V4Z" />
      <path className="sign-cross" fill="none" strokeWidth="2.4" d="M10 6v7.5M6.2 9.8h7.6" />
    </>
  ),
  curse: (
    <>
      <path
        fill="currentColor"
        d="M10 1.5c-4.6 0-7.8 3-7.8 7.2 0 2.5 1.1 4.2 2.8 5.2V17c0 .8.5 1.3 1.3 1.3h7.4c.8 0 1.3-.5 1.3-1.3v-3.1c1.7-1 2.8-2.7 2.8-5.2 0-4.2-3.2-7.2-7.8-7.2Z"
      />
      <g className="sign-face">
        <circle cx="6.8" cy="9.5" r="2.1" />
        <circle cx="13.2" cy="9.5" r="2.1" />
        <path d="m10 11.8 1.2 2.4H8.8Z" />
      </g>
      <path className="sign-cross" strokeWidth="1.1" d="M8.5 16v2.3M11.5 16v2.3" />
    </>
  ),
};

/** The sign of a kind: a globe, a shield or a skull. A word always stands beside it. */
export function Sign({ kind }: { kind: ModifierKind }): ReactNode {
  return (
    <svg className={`sign kind-${kind}`} viewBox="0 0 20 20" aria-hidden="true">
      {SIGNS[kind]}
    </svg>
  );
}

/** The word of a kind with its sign, as a heading for a group of modifiers. */
export function KindName({ kind, note }: { kind: ModifierKind; note?: string }): ReactNode {
  return (
    <span className={`kind-name kind-${kind}`}>
      <Sign kind={kind} />
      <span>{NAMES[kind]}</span>
      {note === undefined ? null : <small>{note}</small>}
    </span>
  );
}

/** One modifier. What it does stands in its tooltip. */
export function Modifier(modifier: ModifierProps): ReactNode {
  const { kind, name, text } = modifier;
  const title = `${NAMES[kind]}: ${name}`;
  return (
    <Hint
      tip={{ title, lines: [text, forWhom(modifier), ...effect(modifier)] }}
      label={title}
      className={`modifier kind-${kind}`}
    >
      <Sign kind={kind} />
      <span>{name}</span>
    </Hint>
  );
}

/** Stands where there could be a modifier and there is none. */
export function NoModifier({ text }: { text: string }): ReactNode {
  return <span className="no-modifier">{text}</span>;
}

/** The bar of what is Global. */
export function ForEveryone({
  note = "for everyone",
  modifiers,
}: {
  note?: string;
  modifiers: readonly GlobalModifier[];
}): ReactNode {
  return (
    <div className="for-everyone">
      <KindName kind="global" note={note} />
      {modifiers.length === 0 ? <NoModifier text="Nothing this time" /> : null}
      {modifiers.map((modifier) => (
        <Modifier key={modifier.name} {...modifier} />
      ))}
    </div>
  );
}
