import { type ReactNode, useEffect } from "react";
import "./paste-box.css";

const carriesFiles = (event: DragEvent): boolean => event.dataTransfer?.types.includes("Files") === true;

/**
 * One line that takes a long text. A file dropped anywhere in the window is handed over too, and the window never
 * opens it in the place of the screen.
 */
export function PasteBox({
  label,
  placeholder,
  text,
  onText,
  onFile,
}: {
  label: string;
  placeholder: string;
  text: string;
  onText: (text: string) => void;
  onFile: (file: File) => void;
}): ReactNode {
  useEffect(() => {
    const over = (event: DragEvent): void => {
      if (carriesFiles(event)) {
        event.preventDefault();
      }
    };
    const drop = (event: DragEvent): void => {
      if (carriesFiles(event)) {
        event.preventDefault();
        const file = event.dataTransfer?.files[0];
        if (file !== undefined) {
          onFile(file);
        }
      }
    };
    window.addEventListener("dragover", over);
    window.addEventListener("drop", drop);
    return () => {
      window.removeEventListener("dragover", over);
      window.removeEventListener("drop", drop);
    };
  }, [onFile]);
  return (
    <textarea
      className="paste-box"
      rows={1}
      wrap="off"
      aria-label={label}
      placeholder={placeholder}
      spellCheck={false}
      value={text}
      onChange={(event) => onText(event.target.value)}
    />
  );
}
