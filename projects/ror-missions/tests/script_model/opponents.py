"""Reads of each opponent what the model needs: his script, his men at the start and what his settings say."""

import math
import re
from contextlib import suppress
from dataclasses import dataclass
from functools import cache
from typing import TYPE_CHECKING, TypedDict, cast

from mission_reading import MISSIONS
from script_model.kinds import CLASS, FOOT, VILLAGER, YARDS
from script_model.men import Spot

if TYPE_CHECKING:
    from collections.abc import Mapping

from ror_missions.army_defaults import with_army
from ror_missions.comfort import switched_on
from ror_missions.conversion import left_out, new_object
from ror_missions.cursor import UnreadableError
from ror_missions.economy import settle
from ror_missions.goals import PERSONS
from ror_missions.guards_home import home_posts
from ror_missions.kept import load
from ror_missions.layout import wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.originals import Original, Player
from ror_missions.settings import Settings, all_settings, numbers, rome_id

# A script counts the levels backwards. By the names of the settings.
LEVELS = {"standard": 3, "moderate": 2, "hard": 1}
GUARDED = ("War Chest", "Artifact", "Ruins", "Wonder")
BESIDE = 16  # Tiles. Who starts so near to such a thing guards it (an assumption).


class RaidPlan(TypedDict):
    """What the settings say of small raids, in the builds that know them."""

    first: list[float]  # Minute of the first one, for standard, moderate and hard.
    pause: float
    size: list[list[int]]  # The first and the largest, for standard, moderate and hard.


@dataclass(frozen=True)
class Opponent:
    name: str  # Mission and number of the player, such as `yamato-4.2`.
    number: int
    text: str
    men: list[tuple[int, str, int, float, float]]  # Unit id, name, class and place.
    settings: Settings  # As the script was written with them.
    home: Spot
    posts: list[Spot]  # Where his soldiers stand at the start, and where those of his town belong.
    thing: Spot | None  # What his guards stand at from the start, when it is a thing.
    beside: int  # So many of his soldiers start beside it.
    rung: list[Spot]  # The posts to which his script calls back who strays. One who follows a thing has none.
    heroes: frozenset[int]  # Their unit ids.
    yards: dict[int, Spot]  # For each class of man, the building where one comes out.
    raids: RaidPlan | None = None

    def numbers(self, level: str) -> dict[str, int]:
        return numbers(level, self.settings)


def names() -> list[str]:
    return [f"{mission}.{number}" for mission, players in all_settings().items() for number in players]


@cache
def units() -> dict[int, tuple[str, int]]:
    """Give the name and the class of each unit id that a script may train or count. Villagers are left out."""
    found: dict[int, tuple[str, int]] = {}
    for name, kind in CLASS.items():
        if kind == VILLAGER:
            continue
        with suppress(UnreadableError):
            found[rome_id(name)] = name, kind
    return found


@cache
def original_of(mission: str) -> Original:
    return wanted(load(MISSIONS[mission]), mission, switched_on())


def _place(player: Player) -> Spot:
    town = [thing for thing in player.objects if object_name(thing.kind) == "Villager"] or list(player.objects)
    if not town:
        return 50, 50
    return sum(thing.x for thing in town) / len(town), sum(thing.y for thing in town) / len(town)


def _posts(text: str) -> list[Spot]:
    """Give the places to which his script calls those back who stray: each is rung around from some distance on."""
    ringed = (
        r"set-goal gl-back-x (\d+)\)\s*\(set-goal gl-back-y (\d+)\)\s*\(up-set-target-point gl-back-x\)"
        r"\s*\(up-filter-distance c: \d"
    )
    found: list[tuple[str, str]] = re.findall(ringed, text)
    return sorted({(float(x), float(y)) for x, y in found})


def _class(name: str) -> int:
    """Give the class of a thing, or 0. A hero is taken for a man on foot when his name says nothing (an assumption)."""
    return CLASS.get(name, FOOT if name in PERSONS else 0)


def opponent(name: str) -> Opponent:
    mission, _, number = name.rpartition(".")
    original = original_of(mission)
    player = original.players[int(number) - 1]
    settings = all_settings()[mission][number]
    things = [thing for thing in player.objects if not left_out(thing.kind)]
    men = [(new_object(t.kind), object_name(t.kind), _class(object_name(t.kind)), t.x, t.y) for t in things]
    buildings = {object_name(thing.kind): (thing.x, thing.y) for thing in things}
    soldiers = [(x, y) for _, name_, kind, x, y in men if kind and name_ != "Villager"]
    guarded = [(t.x, t.y) for what in GUARDED for t in things if object_name(t.kind) == what]
    guarded = [spot for spot in guarded if any(math.dist(spot, each) <= BESIDE for each in soldiers)]
    home = _place(player)
    text = script_for(original, mission, int(number))
    all_of_him = with_army(settle(player, settings), player)
    return Opponent(
        name=name,
        number=int(number),
        text=text,
        men=men,
        settings=all_of_him,
        raids=cast("Mapping[str, RaidPlan]", all_of_him).get("raids"),
        home=home,
        posts=[*soldiers, *home_posts(player), *_posts(text), home],
        rung=_posts(text),
        thing=guarded[0] if guarded else None,
        beside=sum(bool(guarded) and math.dist(guarded[0], each) <= BESIDE for each in soldiers),
        yards={kind: buildings[yard] for kind, yard in YARDS.items() if yard in buildings},
        heroes=frozenset(new_object(thing.kind) for thing in things if object_name(thing.kind) in PERSONS),
    )
