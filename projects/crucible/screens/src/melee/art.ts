/* The pictures of the game that are in the repository. What is not there is drawn by the part that shows it. */

type Pictures = Record<string, string>;

const CIVS: Pictures = import.meta.glob("../../../../../borrowed/game-art/civs/*.webp", {
  eager: true,
  import: "default",
});
const MAPS: Pictures = import.meta.glob("../../../../../borrowed/game-art/maps/*.webp", {
  eager: true,
  import: "default",
});
const MODES: Pictures = import.meta.glob("../../../../../borrowed/game-art/modes/*.webp", {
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

export const civArt = (name: string): string | undefined => named(CIVS, name);
export const mapArt = (name: string): string | undefined => named(MAPS, name);
export const goalArt = (name: string): string | undefined => named(MODES, name);
export const techArt = (name: string): string | undefined => named(TECH, name);
export const iconArt = (name: string): string | undefined => named(ICONS, name);
