import type { ReactNode } from "react";
import "./facts.css";

/** Short facts under small headings. */
export function Facts({ groups }: { groups: readonly { title: string; lines: readonly string[] }[] }): ReactNode {
  return (
    <div className="facts">
      {groups.map(({ title, lines }) => (
        <section key={title}>
          <h3>{title}</h3>
          <ul>
            {lines.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
