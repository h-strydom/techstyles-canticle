import { type ReactNode, useId } from "react";
import { Steady } from "./steady.tsx";
import "./difficulty.css";

/**
 * One step of a scale, from the lowest to the highest: arrows for one step, the bar for a jump. The bar is a group
 * of radio buttons: one stop for the Tab key, and the arrow keys move in it.
 */
export function Difficulty({
  label,
  steps,
  at,
  onChange,
}: {
  label: string;
  steps: readonly [string, ...string[]];
  at: number;
  onChange: (at: number) => void;
}): ReactNode {
  const name = useId();
  const last = steps.length - 1;
  const here = Math.max(0, Math.min(last, at));
  const go = (to: number): void => {
    if (to >= 0 && to <= last && to !== here) {
      onChange(to);
    }
  };
  return (
    <fieldset className="difficulty" aria-label={label}>
      <button type="button" aria-label="Lower" aria-disabled={here === 0} onClick={() => go(here - 1)}>
        ◀
      </button>
      <output aria-live="polite">
        <Steady now={steps[here] ?? steps[0]} all={steps} />
      </output>
      <button type="button" aria-label="Higher" aria-disabled={here === last} onClick={() => go(here + 1)}>
        ▶
      </button>
      <div className="difficulty-bar">
        {steps.map((step, index) => (
          <input
            key={step}
            type="radio"
            name={name}
            aria-label={step}
            title={step}
            checked={index === here}
            className={index < here ? "passed" : ""}
            onChange={() => go(index)}
          />
        ))}
      </div>
    </fieldset>
  );
}
