/* The picture of the game that stands for a boon, named by its folder and file in the borrowed art. */

const PICTURES: Record<string, string> = import.meta.glob(
  "../../../../../borrowed/game-art/{boons,store,signs}/*.webp",
  { eager: true, import: "default" },
);

const named = (name: string): string | undefined =>
  Object.entries(PICTURES).find(([path]) => path.endsWith(`/${name}.webp`))?.[1];

/* A picture that is missing is never an empty frame: another stands in. */
export const boonArt = (name: string): string => named(name) ?? named("boons/unique") ?? "";
