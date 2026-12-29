"""Every direction that a text of ours names is the one the player sees on the map (seen wrong in version 775)."""

import json
import re
from collections.abc import Callable, Iterator
from importlib.resources import files
from statistics import mean
from typing import cast

import pytest

from ror_missions.compass import Place, compass
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from ror_missions.our_words import numbered

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
WORD = r"(?:north|south)(?:-(?:east|west))?|east|west"
NAMED = re.compile(rf"\b({WORD}) of (your town|your camp|the river)\b|\bin the ({WORD})\b", re.IGNORECASE)
ANY = re.compile(rf"\b(?:{WORD})\b", re.IGNORECASE)
WATER = {1, 22}  # Terrain of the original.


def _strings(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for each in cast("dict[str, object]", value).values():
            yield from _strings(each)
    elif isinstance(value, list):
        for each in cast("list[object]", value):
            yield from _strings(each)


def _texts() -> dict[str, list[str]]:
    found = dict[str, list[str]]()
    for name in ("our_words.json", "objectives.json"):
        content = files("ror_missions").joinpath(name).read_text(encoding="utf-8")
        table = cast("dict[str, object]", json.loads(content))
        for mission, words in table.items():
            found.setdefault(mission, []).extend(text for text in _strings(words) if ANY.search(text))
    return {mission: texts for mission, texts in found.items() if texts}


def _middle(things: list[Object]) -> Place:
    return mean(each.x for each in things), mean(each.y for each in things)


def _of(things: tuple[Object, ...], name: str) -> Place:
    return _middle([each for each in things if object_name(each.kind) == name])


def _centre(original: Original) -> Place:
    return original.width / 2, original.height / 2


def _captives(original: Original) -> Place:
    return _of(original.neutral, "Villager")


def _river(original: Original) -> Place:
    """Give the nearest water that lies level with the captives on the screen, to their east or their west."""
    x, y = (int(at) for at in _captives(original))
    for step in range(1, original.width):
        for a, b in ((x + step, y + step), (x - step, y - step)):
            if (
                0 <= a < original.width
                and 0 <= b < original.width
                and original.terrain[b * original.width + a] in WATER
            ):
                return a, b
    raise ValueError("No water lies east or west of the captives.")


type Sight = Callable[[Original], tuple[Place, Place]]  # From where, and to what.

# What each text speaks of, by its mission and by what the direction is seen from.
PLACES: dict[str, dict[str, Sight]] = {
    "ascent-of-egypt-8": {"the map": lambda o: (_centre(o), _of(o.players[1].objects, "Stone Thrower"))},
    "ascent-of-egypt-9": {
        "your town": lambda o: (_of(o.players[0].objects, "Town Center"), _of(o.players[0].objects, "Flag"))
    },
    "glory-of-greece-7": {"the map": lambda o: (_centre(o), _of(o.players[0].objects, "Government Center"))},
    "reign-of-the-hittites-2": {
        "your camp": lambda o: (_middle(list(o.players[0].objects)), _captives(o)),
        "the river": lambda o: (_river(o), _captives(o)),
    },
}


@pytest.mark.parametrize("mission", _texts())
def test_a_direction_in_a_text_is_the_one_the_player_sees(mission: str) -> None:
    for text in _texts()[mission]:
        named = list(NAMED.finditer(text))
        assert len(named) == len(ANY.findall(text)), f"A direction that this test cannot check: {text}"
        for found in named:
            word, seen_from = (found[1], found[2].lower()) if found[1] else (found[3], "the map")
            assert word.lower() == compass(*PLACES[mission][seen_from](MISSIONS[mission])), text


@pytest.mark.parametrize(
    ("there", "word"),
    [((1, -1), "north"), ((1, 1), "east"), ((-1, 1), "south"), ((-1, -1), "west"), ((1, 0), "north-east")],
)
def test_the_top_corner_of_the_map_is_north(there: Place, word: str) -> None:
    assert compass((0, 0), there) == word


def test_our_hints_go_on_with_the_numbers_of_the_original() -> None:
    first, second = numbered("1. One.\n2. Two.\n3. Three.", ["Four.", "Five."])
    assert (first.split()[0], second.split()[0]) == ("4.", "5.")
    assert numbered("No list here.", ["Ours."]) == ["Ours."]
