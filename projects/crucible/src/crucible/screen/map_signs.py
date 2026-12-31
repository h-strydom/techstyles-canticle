"""The icons of the map card: one for each thing that a map rolled, from `data/map_signs.json` and the map's dials.

The data says for each dial where its icon stands, which picture each value shows, and its medal (1 bronze, 2 silver,
3 gold) with the words for the hover. A value or a whole dial that the data does not name still shows, under the words
that its dial gives it, so that a new feature of a map appears by itself.
"""

import json
from collections.abc import Mapping
from functools import cache
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.maps.dials import Dial, Dials, filled
from crucible.maps.land.levels import feature_of, said
from crucible.screen.values import MapRow, MapSign

FILE = Path(__file__).parent / "data" / "map_signs.json"
ANY_ART = "gold-pile"  # where the data has no picture
PLACES = 5  # in a row
_UNKNOWN_ROWS: tuple[MapRow, ...] = ("map", "start")


class _Rule(TypedDict):
    row: MapRow
    at: int
    art: str | dict[str, str]
    values: NotRequired[dict[str, list[object] | None]]  # None: nothing to show
    resource: NotRequired[str]  # which the feature of a map may hold
    also: NotRequired[list[str]]  # dials whose words follow these


@cache
def _rules() -> Mapping[str, list[_Rule]]:
    return cast("dict[str, list[_Rule]]", json.loads(FILE.read_text(encoding="utf-8")))


def _art(rule: _Rule, value: str) -> str:
    art = rule["art"]
    return art if isinstance(art, str) else art.get(value, ANY_ART)


def _sign(rule: _Rule, dial: Dial, value: str, dials: Mapping[str, Dial], values: Dials) -> MapSign | None:
    words, medal = dial.choices[value], 0
    known = rule.get("values", {})
    if value in known:
        found = known[value]
        if found is None:
            return None
        medal, words = cast("int", found[0]), cast("str", found[1])
    if not words:
        return None
    more = [dials[name].choices[values[name]] for name in rule.get("also", []) if name in dials]
    return MapSign(
        _art(rule, value), ", ".join((words, *(each.lower() for each in more))), medal, rule["row"], rule["at"]
    )


def _very_low(rule: _Rule, chosen: Dials) -> MapSign:
    """Show a resource that the feature of the map holds: no medal."""
    where = "pit" if "centre" in chosen else "divide"
    name = rule.get("resource", "")
    words = f"Very low {name}: most of it is in the {where}"
    return MapSign(_art(rule, ""), words, 0, rule["row"], rule["at"])


def _unknown(dial: Dial, value: str, taken: set[tuple[MapRow, int]]) -> MapSign | None:
    words = dial.choices[value]
    places: tuple[tuple[MapRow, int], ...] = tuple((row, at) for row in _UNKNOWN_ROWS for at in range(PLACES))
    free = next((each for each in places if each not in taken), None)
    return MapSign(ANY_ART, words, 0, free[0], free[1]) if words and free else None


def signs(dials: tuple[Dial, ...], chosen: Dials) -> tuple[MapSign, ...]:
    """Give the icons of a map with these dials, of which `chosen` were rolled."""
    values = said(filled(dials, chosen))
    held = feature_of(values)
    known = {dial.name: dial for dial in dials}
    found: list[MapSign] = []
    later: list[Dial] = []
    for dial in dials:
        rules = _rules().get(dial.name)
        if rules is None:
            later.append(dial)
            continue
        for rule in rules:
            if held and rule.get("resource") == held and dial.name != "mines":
                found.append(_very_low(rule, values))
            elif sign := _sign(rule, dial, values[dial.name], known, values):
                found.append(sign)
    for dial in later:  # after those that have their places
        if sign := _unknown(dial, values[dial.name], {(each.row, each.at) for each in found}):
            found.append(sign)
    return tuple(found)
