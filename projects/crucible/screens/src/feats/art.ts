/* The pictures of the feats. Some are signs that other screens have too. A civilisation's feat shows its shield. */
const FEATS: Record<string, string> = import.meta.glob("../../../../../borrowed/game-art/{feats,modes,signs}/*.webp", {
  eager: true,
  import: "default",
});

export const featArt = (name: string): string | undefined =>
  Object.entries(FEATS).find(([path]) => path.endsWith(`/${name}.webp`))?.[1];

/* An achievement names its picture with the folder it is in. */
const GOALS: Record<string, string> = import.meta.glob(
  "../../../../../borrowed/game-art/{boons,feats,modes,store}/*.webp",
  { eager: true, import: "default" },
);

export const goalArt = (name: string): string | undefined =>
  Object.entries(GOALS).find(([path]) => path.endsWith(`/${name}.webp`))?.[1];
