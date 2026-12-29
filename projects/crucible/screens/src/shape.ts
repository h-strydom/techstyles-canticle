/* Checks of what comes from the core. A value has a type only after it passed its check. */

export type Check<T> = (value: unknown) => value is T;
export type Checked<C> = C extends Check<infer T> ? T : never;

export const text: Check<string> = (value): value is string => typeof value === "string";
export const count: Check<number> = (value): value is number => Number.isFinite(value);
export const flag: Check<boolean> = (value): value is boolean => typeof value === "boolean";

export function oneOf<const T extends readonly string[]>(...words: T): Check<T[number]> {
  return (value): value is T[number] => words.some((word) => word === value);
}

export function list<T>(item: Check<T>): Check<T[]> {
  return (value): value is T[] => Array.isArray(value) && value.every(item);
}

export function optional<T>(inner: Check<T>): Check<T | null> {
  return (value): value is T | null => value === null || inner(value);
}

export function record<F extends Record<string, Check<unknown>>>(fields: F): Check<{ [K in keyof F]: Checked<F[K]> }> {
  return (value): value is { [K in keyof F]: Checked<F[K]> } => {
    if (typeof value !== "object" || value === null) {
      return false;
    }
    const found = new Map<string, unknown>(Object.entries(value));
    return Object.entries(fields).every(([name, check]) => check(found.get(name)));
  };
}
