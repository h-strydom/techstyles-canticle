import type { ReactNode } from "react";
import { Hint, type TipText } from "interface";
import "./shield.css";

/* For a civilisation whose picture is not here: a shield of our own, with the start of its name. */
function Drawn({ civilisation }: { civilisation: string }): ReactNode {
  return (
    <svg viewBox="0 0 20 20" aria-hidden="true">
      <path className="shield-ground" d="M2.5 2h15v8c0 4.5-3.5 7-7.5 8.5C6 17 2.5 14.5 2.5 10Z" />
      <text className="shield-letters" x="10" y="12">
        {civilisation.slice(0, 3)}
      </text>
    </svg>
  );
}

/** A picture that fills its room, or a drawn shield with the start of the name. It only shows. */
export function Emblem({ name, art }: { name: string; art?: string | undefined }): ReactNode {
  return art === undefined ? <Drawn civilisation={name} /> : <img src={art} alt="" />;
}

/** The shield of a civilisation. Its name shows on hover and on focus. */
export function Shield({
  civilisation,
  art,
  size = "medium",
  tip = { title: civilisation },
}: {
  civilisation: string;
  /** Its picture. Without one, a shield is drawn. */
  art?: string | undefined;
  size?: "small" | "medium" | "large";
  tip?: TipText;
}): ReactNode {
  return (
    <Hint tip={tip} label={civilisation} className={`shield ${size}`}>
      {art === undefined ? <Drawn civilisation={civilisation} /> : <img src={art} alt="" />}
    </Hint>
  );
}
