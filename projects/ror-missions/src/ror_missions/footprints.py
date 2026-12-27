"""Reads what stands in the way, on foot and by ship, out of the data of both games into footprints.json.

`reach` uses it. It has to run again when the table of the conversion changes, or after an update of the game.
"""

import json
import re
import struct
from pathlib import Path
from typing import cast

from ror_missions.conversion import kinds, left_out, new_object, new_terrain, terrains
from ror_missions.cursor import TEXT_MARK, UnreadableError
from ror_missions.game_tree import read_data
from ror_missions.tree_file import DATA, unpacked

ON_FOOT, BY_SHIP = 7, 3  # The rules for ground of both games. A ship of Return of Rome has another one:
SHIP_OF_ROME = 13
HEAD = 12  # Bytes before the rules for ground: the version, how many rules, and how many terrains.
RULE_PARTS = 5  # Each rule has one number for each terrain, and then four about pictures.

# The front of each object: type, id, two texts, class, three pictures, how it lies dead, hit points, sight, room
# inside, and half its size in x, y and height. The name comes later, and after it the id again.
OBJECT = struct.Struct("<B 7h B h f B 3f")
KIND, NUMBER, TEXT, SIZE = 0, 1, 2, slice(-3, None)
FIRST_OWNER = TEXT_MARK + b"\x04\x00Gaia"  # The objects of nobody come first. Before them stand pictures and sounds.
NEAREST, FARTHEST = OBJECT.size, 420  # Bytes from the front of an object to its name.
STANDING = {10, 80, 90}  # Scenery, buildings and trees. The rest moves, flies, or lies dead.
LARGEST = 20  # Tiles. A larger object is none.
SOLID = 2  # Fills its square, whatever type it has. The Ruins have the type of a unit, and fill 3 by 3 tiles.
WHOLE_TILE = 0.5  # Half the size of an object that fills a tile.

type _Blocks = dict[int, tuple[float, float]]


def _objects(content: bytes) -> dict[int, tuple[int, float, float, float]]:
    """Find each object by its name and by its id on both sides. The parts between have a form that we do not need."""
    found: dict[int, tuple[int, float, float, float]] = {}
    for mark in re.compile(re.escape(TEXT_MARK) + rb"(..)", re.DOTALL).finditer(content, content.find(FIRST_OWNER)):
        name = mark.start()
        end = name + 4 + int.from_bytes(mark[1], "little")
        number = int.from_bytes(content[end : end + 2], "little")
        if number in found:
            continue
        for start in range(name - NEAREST, name - FARTHEST, -1):
            values = cast("tuple[float, ...]", OBJECT.unpack_from(content, start))
            named = number > 0 or values[TEXT] > 0  # 0 is also what empty bytes hold.
            fits = values[NUMBER] == number and values[KIND] in range(10, 91, 5) and named
            if fits and all(0 <= size < LARGEST for size in values[SIZE]):
                x, y, height = values[SIZE]
                found[number] = (int(values[KIND]), round(x, 2), round(y, 2), round(height, 2))
                break
    return found


def _original(installation: Path) -> dict[str, object]:
    content = unpacked(installation / DATA)
    rules, count = struct.unpack_from("<HH", content, 8)

    def ground(rule: int) -> list[int]:
        row = struct.unpack_from(f"<{count}f", content, HEAD + 4 * rules + 4 * RULE_PARTS * count * rule)
        return [kind for kind in terrains() if row[kind] > 0]

    objects = _objects(content)
    missing = [kind for kind in kinds() if kind not in objects]
    if missing:
        raise UnreadableError(f"The data file has no object {missing[0]} in a form that we know.")
    blocks: _Blocks = {}
    for kind in kinds():
        what, x, y, height = objects[kind]
        # Without a height nothing is in the way. A farm is like that, and so are paths and flares.
        if what in STANDING and height > 0 and max(x, y) >= WHOLE_TILE:
            blocks[kind] = (x, y)
    return {"foot": ground(ON_FOOT), "ship": ground(BY_SHIP), "blocks": blocks}


def _rome(path: Path) -> dict[str, object]:
    data = read_data(path)
    nobody, somebody = data.civs[0].units, data.civs[1].units

    def ground(rule: int) -> list[int]:
        row = data.terrain_restrictions[rule].passable_buildable_dmg_multiplier
        return [kind for kind in sorted({new_terrain(old) for old in terrains()}) if row[kind] > 0]

    blocks: _Blocks = {}
    for kind in sorted({new_object(old) for old in kinds() if not left_out(old)}):
        thing = nobody[kind] or somebody[kind]
        if thing is None:
            raise UnreadableError(f"Return of Rome has no object {kind}, and the table names it.")
        if (thing.obstruction_type == SOLID or (thing.type in STANDING and thing.obstruction_type)) and max(
            thing.collision_size_x, thing.collision_size_y
        ) >= WHOLE_TILE:
            blocks[kind] = (round(thing.collision_size_x, 2), round(thing.collision_size_y, 2))
    return {"foot": ground(ON_FOOT), "ship": ground(SHIP_OF_ROME), "blocks": blocks}


def footprints(installation: Path, data: Path) -> str:
    """Return the text of footprints.json, for the ground and the objects that the table of the conversion names."""
    games = {"original": _original(installation), "rome": _rome(data)}
    blocks = [
        f"  {json.dumps(name)}: {{\n"
        + ",\n".join(f"    {json.dumps(part)}: {json.dumps(value)}" for part, value in game.items())
        + "\n  }"
        for name, game in games.items()
    ]
    return "{\n" + ",\n".join(blocks) + "\n}\n"
