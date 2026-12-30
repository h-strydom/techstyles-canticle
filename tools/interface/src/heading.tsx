import type { ReactNode } from "react";
import "./heading.css";

/** The top of a screen: its name, one line about it, and what can be done with the whole screen at the right. */
export function Heading({
  title,
  about,
  children,
}: {
  title: string;
  about?: string;
  children?: ReactNode;
}): ReactNode {
  return (
    <header className="heading">
      <h1>{title}</h1>
      {about === undefined ? null : <p>{about}</p>}
      {children === undefined ? null : <div className="heading-actions">{children}</div>}
    </header>
  );
}
