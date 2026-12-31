"""The icons of the map card: one for each thing that a map rolled, from `data/map_signs.json` and the map's dials.

The data says for each dial in which row and order its icon stands, which picture each value shows, and its medal
(1 bronze, 2 silver, 3 gold) with the words for the hover. A value or a whole dial that the data does not name still
shows, under the words that its dial gives it, so that a new feature of a map appears by itself. A value without a
picture here has the sign that the map gives it (`corners.PICTURES`).
"""

import json
from collections.abc import Mapping
from functools import cache
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.maps.dials import Dial, Dials, filled
from crucible.maps.land.levels import feature_of, said
from crucible.screen.corners import PICTURES
from crucible.screen.values import MapRow, MapSign

FILE = Path(__file__).parent / "data" / "map_signs.json"
ANY_ART = "gold-pile"  # where the data has no picture
ROWS: tuple[MapRow, ...] = ("resources", "map", "start")
_LAST = 99  # the order of what the data does not name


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


def _art(rule: _Rule, dial: str, value: str) -> str:
    art = rule["art"]
    if isinstance(art, str):
        return art
    return art.get(value) or PICTURES.get(f"{dial}={value}", ANY_ART)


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
        _art(rule, dial.name, value), ", ".join((words, *(each.lower() for each in more))), medal, rule["row"]
    )


def _very_low(rule: _Rule, chosen: Dials) -> MapSign:
    """Show a resource that the feature of the map holds: no medal."""
    where = "pit" if "centre" in chosen else "divide"
    name = rule.get("resource", "")
    words = f"Very low {name}: most of it is in the {where}"
    return MapSign(_art(rule, "", ""), words, 0, rule["row"])


def _order(rule: _Rule) -> tuple[int, int]:
    return ROWS.index(rule["row"]), rule["at"]


def signs(dials: tuple[Dial, ...], chosen: Dials) -> tuple[MapSign, ...]:
    """Give the icons of a map with these dials, of which `chosen` were rolled, in the order of the card.

    What did not roll has no icon and leaves no place.
    """
    values = said(filled(dials, chosen))
    held = feature_of(values)
    known = {dial.name: dial for dial in dials}
    found: list[tuple[tuple[int, int], MapSign]] = []
    for dial in dials:
        rules = _rules().get(dial.name)
        if rules is None:  # after what the map has
            if words := dial.choices[values[dial.name]]:
                found.append(((ROWS.index("map"), _LAST), MapSign(ANY_ART, words, 0, "map")))
            continue
        for rule in rules:
            if held and rule.get("resource") == held and dial.name != "mines":
                found.append((_order(rule), _very_low(rule, values)))
            elif sign := _sign(rule, dial, values[dial.name], known, values):
                found.append((_order(rule), sign))
    return tuple(sign for _, sign in sorted(found, key=lambda each: each[0]))
