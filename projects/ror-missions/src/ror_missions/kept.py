"""Keeps a mission of AoE1 DE as text, with everything that `originals.read` finds and nothing else.

So the repository can hold the missions without the scenario files, which carry the game's AI. The words of the form
are fixed here, and a file with any other word does not load.
"""

import hashlib
import json
import struct
from collections.abc import Callable, Iterable
from dataclasses import astuple, fields
from functools import cache, partial
from pathlib import Path
from types import MappingProxyType
from typing import cast

from ror_missions.campaigns import Mission, campaign_files, missions_in
from ror_missions.cursor import UnreadableError
from ror_missions.originals import Condition, Object, Original, Player, read

KEPT = Path(__file__).parents[4] / "borrowed" / "aoe1-de"  # What `keep` saved of AoE1 DE (decision 0018).
MISSIONS, CAMPAIGNS = "missions", "campaigns.json"

type _Value = str | int | float | bool | list[_Value] | dict[str, _Value]
_PLAYER = tuple(field.name for field in fields(Player))
_CONDITION = tuple(field.name for field in fields(Condition))
_KEYS = ("campaign", "number", "title", "sha256", "width", "height", "victory", "messages")
_MAP = ("terrain", "heights", "players", "neutral", "ownerless")


def checksum(mission: Mission) -> str:
    """Return the SHA-256 of the scenario file of the game, which the repository does not hold."""
    if mission.content.startswith(b"{"):
        return str(cast("dict[str, _Value]", json.loads(mission.content))["sha256"])
    return hashlib.sha256(mission.content).hexdigest()


def _short(value: float) -> float:
    """Give the shortest number that is the same four bytes in the file."""
    for digits in range(1, 10):
        found = float(f"{value:.{digits}g}")
        if struct.pack("<f", found) == struct.pack("<f", value):
            return int(found) if found.is_integer() else found
    return value


def _exact(value: float) -> float:
    (found,) = struct.unpack("<f", struct.pack("<f", value))
    return found


def _line(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _things(things: tuple[Object, ...]) -> str:
    """Write one object on each line: number, kind, x, y, z, rotation and state."""
    rows = [
        _line([each.id, each.kind, *map(_short, (each.x, each.y, each.z, each.rotation)), each.state])
        for each in things
    ]
    return "[\n" + ",\n".join(rows) + "\n]" if rows else "[]"


def _rows(tiles: bytes, width: int) -> str:
    """Write the tiles as two hex digits each, one row on each line."""
    return (
        "[\n" + ",\n".join(_line(tiles[place : place + width].hex()) for place in range(0, len(tiles), width)) + "\n]"
    )


def _player(player: Player) -> str:
    parts = {
        name: _things(player.objects)
        if name == "objects"
        else _line([astuple(each) for each in player.conditions])
        if name == "conditions"
        else _line(cast("object", getattr(player, name)))
        for name in _PLAYER
    }
    return "{" + ",\n".join(f"{_line(name)}:{text}" for name, text in parts.items()) + "}"


def as_text(mission: Mission) -> str:
    """Write a mission as JSON, always in the same way."""
    original = read(mission.content)
    parts = {
        "campaign": _line(mission.campaign),
        "number": _line(mission.number),
        "title": _line(mission.title),
        "sha256": _line(checksum(mission)),
        "width": _line(original.width),
        "height": _line(original.height),
        "victory": _line(original.victory),
        "messages": _line(original.messages),
        "terrain": _rows(original.terrain, original.width),
        "heights": _rows(original.heights, original.width),
        "players": "[\n" + ",\n".join(map(_player, original.players)) + "\n]",
        "neutral": _things(original.neutral),
        "ownerless": _things(original.ownerless),
    }
    return "{" + ",\n".join(f"{_line(name)}:{text}" for name, text in parts.items()) + "}\n"


def _objects(rows: list[list[float]]) -> tuple[Object, ...]:
    return tuple(
        Object(int(number), int(kind), _exact(x), _exact(y), _exact(z), _exact(rotation), int(state))
        for number, kind, x, y, z, rotation, state in rows
    )


def _condition(row: list[_Value]) -> Condition:
    values: dict[str, object] = dict(zip(_CONDITION, row, strict=True))
    values["area"] = tuple(cast("list[int]", values["area"]))
    return Condition(**values)  # pyright: ignore[reportArgumentType] the words are checked, and tests read all fields back


def _player_from(found: dict[str, _Value]) -> Player:
    if tuple(found) != _PLAYER:
        raise UnreadableError("A player has other words than the form allows.")
    values: dict[str, object] = {
        name: tuple(cast("list[object]", value)) if isinstance(value, list) else value for name, value in found.items()
    }
    values["objects"] = _objects(cast("list[list[float]]", found["objects"]))
    values["conditions"] = tuple(_condition(row) for row in cast("list[list[_Value]]", found["conditions"]))
    return Player(**values)  # pyright: ignore[reportArgumentType] as above


# A kept mission is read for its name and again for its content, by every caller: parse each text once. So an
# Original must not be changed in place.
@cache
def from_text(text: str) -> tuple[Mission, Original]:
    """Read a mission back. Its content is this text, because the scenario file stays with the game.

    Raises:
        UnreadableError: the text has another form.
    """
    try:
        found = cast("dict[str, _Value]", json.loads(text))
    except json.JSONDecodeError as problem:
        raise UnreadableError("The mission is no JSON.") from problem
    if tuple(found) != (*_KEYS, *_MAP):
        raise UnreadableError("The mission has other words than the form allows.")
    terrain, heights = (bytes.fromhex("".join(cast("list[str]", found[name]))) for name in ("terrain", "heights"))
    neutral, ownerless = (_objects(cast("list[list[float]]", found[name])) for name in ("neutral", "ownerless"))
    mission = Mission(str(found["campaign"]), cast("int", found["number"]), str(found["title"]), text.encode())
    return mission, Original(
        width=cast("int", found["width"]),
        height=cast("int", found["height"]),
        victory=MappingProxyType(cast("dict[str, int]", found["victory"])),
        players=tuple(_player_from(each) for each in cast("list[dict[str, _Value]]", found["players"])),
        messages=tuple(cast("list[int]", found["messages"])),
        terrain=terrain,
        heights=heights,
        neutral=neutral,
        ownerless=ownerless,
    )


def load(mission: Mission) -> Original:
    """Read a mission, whether it comes from the game or from the repository."""
    return from_text(mission.content.decode())[1] if mission.content.startswith(b"{") else read(mission.content)


def _kept(folder: Path) -> list[Mission]:
    """Give the missions that the repository holds, in the order of the game."""
    order = cast("list[dict[str, str]]", json.loads((folder / CAMPAIGNS).read_text(encoding="utf-8")))
    places = {each["folder"]: place for place, each in enumerate(order)}
    paths = sorted(
        (folder / MISSIONS).glob("*.json"),
        key=lambda path: (places[path.stem.rpartition("-")[0]], int(path.stem.rpartition("-")[2])),
    )
    return [from_text(path.read_text(encoding="utf-8"))[0] for path in paths]


def sources(folder: Path) -> dict[str, Callable[[], Iterable[Mission]]]:
    """Give the missions of an installed game by campaign file, or those that the repository keeps."""
    if (folder / MISSIONS).is_dir():
        return {MISSIONS: partial(_kept, folder)}
    return {path.name: partial(missions_in, path) for path in campaign_files(folder)}


def all_missions(folder: Path) -> list[Mission]:
    return [mission for missions in sources(folder).values() for mission in missions()]


def one_campaign(missions: list[Mission], campaign: str) -> tuple[Mission, ...]:
    """Find the missions of a campaign by a part of its name."""
    names = list(dict.fromkeys(mission.campaign for mission in missions))
    fitting = [name for name in names if campaign.casefold() in name.casefold()]
    if len(fitting) != 1:
        found = ", ".join(fitting or names)
        raise UnreadableError(f"Name one campaign. {'These fit' if fitting else 'There are'}: {found}")
    return tuple(mission for mission in missions if mission.campaign == fitting[0])


def one_mission(folder: Path, campaign: str, number: int) -> Mission:
    """Find a mission by a part of the campaign's name and its number."""
    missions = one_campaign(all_missions(folder), campaign)
    for mission in missions:
        if mission.number == number:
            return mission
    raise UnreadableError(f"{missions[0].campaign} has no mission {number}.")
