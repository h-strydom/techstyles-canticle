import type { ReactNode } from "react";
import "./name-field.css";

/**
 * A name that is changed where it stands. It is a field all the time, so nothing moves when it is clicked.
 * Enter or leaving it keeps the name. Escape brings the old one back.
 */
export function NameField({
  label,
  name,
  onName,
}: {
  label: string;
  name: string;
  onName: (name: string) => void;
}): ReactNode {
  return (
    <input
      className="name-field"
      aria-label={label}
      defaultValue={name}
      key={name}
      maxLength={32}
      spellCheck={false}
      onBlur={(event) => {
        const written = event.target.value.trim();
        if (written === "" || written === name) {
          event.target.value = name;
        } else {
          onName(written);
        }
      }}
      onKeyDown={(event) => {
        if (event.key === "Escape") {
          event.currentTarget.value = name;
        }
        if (event.key === "Escape" || event.key === "Enter") {
          event.currentTarget.blur();
        }
      }}
    />
  );
}
