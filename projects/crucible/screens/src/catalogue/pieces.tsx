import {
  BoonSlot,
  Dials,
  Emblem,
  ItemSlot,
  MapTile,
  PieceSlot,
  Picture,
  Rarity,
  Shield,
  ShardBar,
} from "../parts/index.ts";
import { ART } from "./art.ts";
import type { Entry } from "interface/catalogue";

const nothing = (): void => undefined;
const GOAL = { name: "Kill the King", text: "Kill every enemy King", art: ART.regicide };
const AXEMAN = { title: "Throwing Axeman", lines: ["Castle unit of the Franks", "Click to swap"] };

export const PIECES: Entry[] = [
  {
    part: Emblem,
    use: "A picture that fills its room, on a tile or in a grid.",
    states: {
      "with its picture": <Emblem name="Franks" art={ART.franks} />,
      "without its picture": <Emblem name="Britons" />,
    },
  },
  {
    part: Shield,
    use: "Three sizes. The name shows on hover and on focus.",
    states: {
      large: <Shield civilisation="Franks" art={ART.franks} size="large" />,
      medium: <Shield civilisation="Celts" art={ART.celts} />,
      small: <Shield civilisation="Goths" art={ART.goths} size="small" />,
      "without its picture": <Shield civilisation="Britons" size="large" />,
    },
  },
  {
    part: ShardBar,
    use: "How far the Shards reach toward a price. Green, they are enough.",
    states: {
      "part of the way": <ShardBar toward={6} cost={15} />,
      enough: <ShardBar toward={15} cost={15} ready />,
      "bought already": <ShardBar toward={15} cost={15} owned />,
      "of Glory": <ShardBar toward={4} cost={10} tone="glory" />,
    },
  },
  {
    part: MapTile,
    use: "The goal sits in the top corner.",
    states: {
      plain: <MapTile name="Arabia" art={ART.arabia} />,
      "without its picture": <MapTile name="Black Forest" />,
      "with its goal": <MapTile name="Golden Pit" art={ART.goldenPit} goal={GOAL} dials={["Gold in the middle"]} />,
    },
  },
  {
    part: Dials,
    use: "A few words name the dials of this roll. The room of two rows is kept.",
    states: {
      one: <Dials dials={["Open start"]} />,
      four: <Dials dials={["Gold in the middle", "Arena walls", "Little food", "Ponds"]} />,
    },
  },
  {
    part: Rarity,
    wide: true,
    use: "Diamonds and the word, always both.",
    states: {
      normal: <Rarity of="piece" level="normal" />,
      improved: <Rarity of="piece" level="improved" />,
      perfect: <Rarity of="piece" level="perfect" />,
      "normal item": <Rarity of="item" level="normal" />,
      magic: <Rarity of="item" level="magic" />,
      rare: <Rarity of="item" level="rare" />,
      epic: <Rarity of="item" level="epic" />,
      legendary: <Rarity of="item" level="legendary" />,
      unique: <Rarity of="item" level="unique" />,
    },
  },
  {
    part: Picture,
    use: "A picture in the frame of its level.",
    states: {
      normal: <Picture art={ART.axeman} level="normal" alt="Throwing Axeman" />,
      rare: <Picture art={ART.boots} level="rare" alt="Marching Boots" />,
      epic: <Picture art={ART.compass} level="epic" alt="Engineer's Compass" />,
      unique: <Picture art={ART.crownOfGlass} level="unique" alt="Crown of Glass" />,
    },
  },
  {
    part: PieceSlot,
    wide: true,
    use: "A piece of a civilisation in your build.",
    states: {
      unit: (
        <PieceSlot
          name="Throwing Axeman"
          detail="Castle unit"
          level="normal"
          picture={{ art: ART.axeman }}
          tip={AXEMAN}
          onPick={nothing}
        />
      ),
      "swapped bonus": (
        <PieceSlot
          name="Furor Celtica"
          detail="Celts"
          level="perfect"
          picture={{ shield: ART.celts }}
          swapped
          tip={{ title: "Furor Celtica", lines: ["Click to swap"] }}
          onPick={nothing}
        />
      ),
      "locked in": (
        <PieceSlot
          name="A bonus with a name too long for its slot"
          detail="Civ bonus"
          level="improved"
          picture={{ shield: ART.franks }}
          tip={{ title: "A long name", lines: ["Locked in"] }}
          fixed
        />
      ),
    },
  },
  {
    part: ItemSlot,
    wide: true,
    use: "One of your item slots.",
    states: {
      "can be changed": (
        <ItemSlot
          name="Marching Boots"
          level="rare"
          art={ART.boots}
          tip={{ title: "Marching Boots", lines: ["Infantry move 7% faster"] }}
          onPick={nothing}
        />
      ),
      "a long name": (
        <span className="sample-narrow">
          <ItemSlot
            name="An item with a name too long for its slot"
            level="legendary"
            art={ART.compass}
            tip={{ title: "A long name" }}
            onPick={nothing}
          />
        </span>
      ),
      "locked in": (
        <ItemSlot
          name="Padded Jerkin"
          level="rare"
          art={ART.jerkin}
          tip={{ title: "Padded Jerkin", lines: ["Locked in"] }}
          fixed
        />
      ),
    },
  },
  {
    part: BoonSlot,
    use: "A place for a Boon of the run.",
    states: {
      taken: <BoonSlot boon={{ name: "Plate mail", text: "Your infantry can research Plate Mail Armor" }} />,
      "still to be won": <BoonSlot after="battle II" />,
    },
  },
];
