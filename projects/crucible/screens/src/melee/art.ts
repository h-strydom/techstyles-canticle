/* The pictures of the game that are in the repository. What is not there is drawn by the part that shows it. */

type Pictures = Record<string, string>;

const CIVS: Pictures = import.meta.glob("../../../../../borrowed/game-art/civs/*.webp", {
  eager: true,
  import: "default",
});
const ITEMS: Pictures = import.meta.glob("../../../../../borrowed/game-art/items/*.webp", {
  eager: true,
  import: "default",
});
const MAPS: Pictures = import.meta.glob("../../../../../borrowed/game-art/maps/*.webp", {
  eager: true,
  import: "default",
});
/* The sign of a goal, and what a roll has: the columns of a run show these. */
const SIGNS: Pictures = import.meta.glob("../../../../../borrowed/game-art/{modes,signs}/*.webp", {
  eager: true,
  import: "default",
});

const ROLLS: Pictures = import.meta.glob("../../../../../borrowed/game-art/rolls/*.webp", {
  eager: true,
  import: "default",
});
const TECH: Pictures = import.meta.glob("../../../../../borrowed/game-art/tech/*.webp", {
  eager: true,
  import: "default",
});
const ICONS: Pictures = import.meta.glob("../../../../../borrowed/game-art/icons/*.webp", {
  eager: true,
  import: "default",
});

function named(pictures: Pictures, name: string): string | undefined {
  return Object.entries(pictures).find(([path]) => path.endsWith(`/${name}.webp`))?.[1];
}

export const itemArt = (id: string): string | undefined => named(ITEMS, id);
export const civArt = (name: string): string | undefined => named(CIVS, name);
export const mapArt = (name: string): string | undefined => named(MAPS, name);
export const techArt = (name: string): string | undefined => named(TECH, name);
export const iconArt = (name: string): string | undefined => named(ICONS, name);
/* A feature whose picture is not here yet shows a pile of gold. */
export const rollArt = (name: string): string | undefined =>
  named(ROLLS, name) ?? named(SIGNS, name) ?? named(ROLLS, "gold-pile");
export const signArt = (name: string): string | undefined => named(SIGNS, name);
