"""What differs from the original in the rules of a mission, because Return of Rome or the owner's rules need it.

The document of each mission says why under "Differences from the original". changes.json holds the stances.
"""

import json
import struct
from dataclasses import replace
from functools import cache
from importlib.resources import files
from typing import TypedDict, cast

from ror_missions.allowed import WONDER, wonder_builders
from ror_missions.names import object_name
from ror_missions.originals import Object, Original

ALLY, NEUTRAL, ENEMY = 0, 1, 3


class Reinforcements(TypedDict):
    """New soldiers for an opponent: where they appear, where they go, and which camp sends which."""

    player: int
    at: list[int]
    to: list[int]
    every: int  # Seconds.
    most: int  # Of one kind at a time.
    camps: dict[str, list[int]]  # The soldier, and the place of the Town Center that must stand.


Ends = TypedDict(
    "Ends",
    {
        "a Wonder wins for": list[int],
        "lost with": str,
        "lost without units": bool,
        "no way to win for": list[int],
        "only the goals": bool,
    },
    total=False,
)


class Tribute(TypedDict):
    """An ally who asks for gold again and again, and becomes an enemy when it does not come."""

    player: int
    gold: int
    every: int  # Seconds of the game.
    within: int
    friends: list[int]  # Who go to war with him when you do.


class Storm(TypedDict):
    """An army that all goes at once: first over the fields of the person, and then into his city again and again."""

    player: int
    first: int  # Seconds of the game.
    fields: tuple[int, int]
    then: int
    city: tuple[int, int]
    every: int


_Changes = TypedDict(
    "_Changes",
    {
        "war from the start": dict[str, list[list[int]]],
        "peace until war": dict[str, list[list[int]]],  # The first sees the second as an ally.
        "neutral from the start": dict[str, list[list[int]]],  # Both ways.
        "handed over by a trigger": dict[str, list[list[int]]],  # A place in a camp of nobody without a building.
        "found, not yours at the start": dict[str, dict[str, list[int]]],  # Kind: your things from this row on.
        "goes without": dict[str, dict[str, list[str]]],  # What the owner does not want in a mission.
        "seconds for a Wonder": dict[str, int],  # So long one villager of the person builds. The game has 3500.
        "your flags are nobody's": list[str],  # Because one stands beside a town that waits for you.
        "stands still": dict[str, list[int]],
        "holds back": dict[str, dict[str, list[str]]],  # Only these things of his stand still.
        "stands guard": dict[str, list[int]],
        "only live there": dict[str, list[int]],  # Players whose villagers do no work.
        "no shared sight": dict[str, list[list[int]]],  # Allies who see nothing of each other.
        "Wonder victory of the game": list[str],  # Its own banner and countdown, in place of our triggers.
        "asks tribute": dict[str, Tribute],
        "ends otherwise": dict[str, Ends],
        "placed at the start": dict[str, dict[str, list[tuple[int, float, float]]]],  # Kind of the original, x, y.
        "reinforcements": dict[str, Reinforcements],
        "storms": dict[str, Storm],
    },
)


@cache
def _changes() -> _Changes:
    return cast("_Changes", json.loads(files("ror_missions").joinpath("changes.json").read_text(encoding="utf-8")))


def missions_with_changes() -> set[str]:
    return {mission for part in _changes().values() for mission in cast("dict[str, object] | list[str]", part)}


def tribute(mission: str) -> Tribute | None:
    """Give the ally who asks the person for gold."""
    return _changes()["asks tribute"].get(mission)


def counts_wonders_itself(mission: str) -> bool:
    """Say whether the game counts a standing Wonder in this mission: 300 of its years, some 25 minutes."""
    return mission in _changes()["Wonder victory of the game"]


def peaceful(mission: str) -> set[tuple[int, int]]:
    """Give the pairs of whom the first sees the second as an ally, though the file says neutral.

    In Return of Rome soldiers of neutral players fight as soon as they meet. Two allies leave each other alone.
    """
    return {(one, other) for one, other in _changes()["peace until war"].get(mission, [])}


def seconds_for_wonder(mission: str) -> int | None:
    """Say how long one villager of the person builds a Wonder, when it is not the time of the game."""
    return _changes()["seconds for a Wonder"].get(mission)


def still(mission: str) -> list[int]:
    """Give the players whose soldiers never take a step by themselves. Enemies in Return of Rome run at each other."""
    return _changes()["stands still"].get(mission, [])


def only_live_there(mission: str) -> list[int]:
    """Give the players whose villagers gather, build and defend nothing."""
    return _changes()["only live there"].get(mission, [])


def goes_without(mission: str) -> dict[str, list[str]]:
    """Give what each player of a mission goes without, beside what the file switches off."""
    return _changes()["goes without"].get(mission, {})


def unshared(mission: str) -> list[tuple[int, int]]:
    """Give the pairs of allies who do not share what they see."""
    return [(one, other) for one, other in _changes()["no shared sight"].get(mission, [])]


def held_back(mission: str, player: int) -> list[str]:
    """Give the names of the things that this player keeps where they stand, while his others may leave."""
    return _changes()["holds back"].get(mission, {}).get(str(player), [])


def guards(mission: str) -> list[int]:
    """Give the players whose soldiers only guard their places."""
    return _changes()["stands guard"].get(mission, [])


def ends(mission: str) -> Ends:
    """Say how a mission is won and lost otherwise than its file says. The rules tell who saw it."""
    return _changes()["ends otherwise"].get(mission, Ends())


def reinforcements(mission: str) -> Reinforcements | None:
    """Say who gets new soldiers in this mission."""
    return _changes()["reinforcements"].get(mission)


def storm(mission: str) -> Storm | None:
    """Say whose whole army storms the city of the person in this mission."""
    return _changes()["storms"].get(mission)


def _as_saved(value: float) -> float:
    """Give a place as a scenario holds it, which has fewer digits. So the built one compares equal."""
    return struct.unpack("<f", struct.pack("<f", value))[0]


def _height(original: Original, x: float, y: float) -> int:
    """Give the height of the ground, at which a thing has to stand so that it does not stand sunk in a hill."""
    if x >= original.width or y >= original.height:  # Only a small map that a test made up is left so.
        return 0
    return original.heights[int(y) * original.width + int(x)]


def _placed(original: Original, mission: str) -> Original:
    """Put what a player gets beside what the file gives him, with numbers that nothing else has."""
    if not (extra := _changes()["placed at the start"].get(mission)):
        return original
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    number = max(thing.id for thing in things)
    players = list(original.players)
    for owner, placed in extra.items():
        new = list[Object]()
        for kind, x, y in placed:
            number += 1
            new.append(Object(number, kind, _as_saved(x), _as_saved(y), _height(original, x, y)))
        place = int(owner) - 1
        players[place] = replace(players[place], objects=(*players[place].objects, *new))
    return replace(original, players=tuple(players))


def handed_over(mission: str) -> list[tuple[int, int]]:
    """Give a place in each camp of nobody that a trigger hands over though it has no building.

    A computer player stands near these, and what belongs to nobody is for the person (the owner, on Raid on Babylon).
    """
    return [(x, y) for x, y in _changes()["handed over by a trigger"].get(mission, [])]


def found_later(original: Original, mission: str) -> tuple[Object, ...]:
    """Give what the person is to find, though the file has it as his from the start."""
    found = _changes()["found, not yours at the start"].get(mission, {})
    return tuple(
        thing
        for thing in original.players[0].objects
        for kind, (row,) in found.items()
        if object_name(thing.kind) == kind and thing.y >= row
    )


def _waiting(original: Original, mission: str) -> Original:
    """Give it to nobody. A trigger gives it to the person when he comes (handover.py)."""
    if not (lost := found_later(original, mission)):
        return original
    person, *others = original.players
    mine = replace(person, objects=tuple(thing for thing in person.objects if thing not in lost))
    return replace(original, players=(mine, *others), neutral=(*original.neutral, *lost))


def on_top_of(original: Original, mission: str) -> Original:
    """Switch off what the owner wants nobody to have, and let fight or live in peace who does it there.

    That is the Wonder for everybody to whom it is of no use, and some technologies in single missions.
    """
    pairs = _changes()["war from the start"].get(mission, [])
    at_war = {(one, other) for one, other in pairs} | {(other, one) for one, other in pairs}
    in_peace = peaceful(mission)
    spared = _changes()["neutral from the start"].get(mission, [])
    neutral = {(one, other) for one, other in spared} | {(other, one) for one, other in spared}
    without = goes_without(mission)
    builders = {player.number for player in wonder_builders(original)}
    original = _waiting(_placed(original, mission), mission)
    players = [
        replace(
            player,
            stances=tuple(
                ENEMY
                if (player.number, other) in at_war
                else ALLY
                if (player.number, other) in in_peace
                else NEUTRAL
                if (player.number, other) in neutral
                else stance
                for other, stance in enumerate(player.stances, start=1)
            ),
            switched_off=(
                *player.switched_off,
                *(() if player.number in builders or WONDER in player.switched_off else (WONDER,)),
                *without.get(str(player.number), ()),
            ),
        )
        for player in original.players
    ]
    if mission in _changes()["your flags are nobody's"]:
        person, *others = players
        flags = tuple(thing for thing in person.objects if object_name(thing.kind) == "Flag")
        rest = tuple(thing for thing in person.objects if thing not in flags)
        return replace(original, players=(replace(person, objects=rest), *others), neutral=(*original.neutral, *flags))
    return replace(original, players=tuple(players))
