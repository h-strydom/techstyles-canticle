"""Compares a scenario of Return of Rome with its original, so that nothing is lost without a word.

The scenario is read by `written`, and not by the library that wrote it. So any file can be compared, also one that
another converter made.
"""

from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field

from ror_missions.conversion import (
    civilization,
    left_out,
    new_object,
    new_terrain,
    object_change,
    switched,
    terrain_change,
)
from ror_missions.originals import AGES, Object, Original, Player
from ror_missions.written import Taker, Written

type _Place = tuple[int, int, float, float, float, float]


@dataclass
class Comparison:
    """What is equal, what differs for a reason, and what is wrong."""

    tiles: int = 0
    kept: int = 0
    left_out: Counter[str] = field(default_factory=Counter)
    substitutes: Counter[str] = field(default_factory=Counter)
    wrong: list[str] = field(default_factory=list)


def _ground(original: Original, written: Written, found: Comparison) -> None:
    for tile, (old, new) in enumerate(zip(original.terrain, written.terrain, strict=True)):
        found.tiles += 1
        place = f"({tile % original.width}, {tile // original.width})"
        change = terrain_change(old)
        if new == new_terrain(old):
            if change:
                found.substitutes[f"terrain {change}"] += 1
        else:
            found.wrong.append(f"Tile {place} is terrain {new}, and should be {new_terrain(old)}.")
        if original.heights[tile] != written.heights[tile]:
            found.wrong.append(f"Tile {place} has height {written.heights[tile]}, not {original.heights[tile]}.")


def _wanted(owner: int, thing: Object, kind: int) -> _Place:
    return owner, kind, thing.x, thing.y, thing.z, thing.rotation


def _things(original: Original, written: Written, found: Comparison) -> None:
    for thing in original.ownerless:
        found.left_out[f"object of kind {thing.kind} is left out: its owner does not take part"] += 1
    there = Counter((each.owner, each.kind, each.x, each.y, each.z, each.rotation) for each in written.objects)
    owners = [(0, original.neutral), *((player.number, player.objects) for player in original.players)]
    for owner, things in owners:
        for thing in things:
            change = object_change(thing.kind)
            if left_out(thing.kind):
                found.left_out[f"object {change}"] += 1
                continue
            if change:
                found.substitutes[f"object {change}"] += 1
            wanted = _wanted(owner, thing, new_object(thing.kind))
            if there[wanted]:
                there[wanted] -= 1
                found.kept += 1
            else:
                found.wrong.append(f"Object {wanted[1]} of player {owner} at ({thing.x}, {thing.y}) is missing.")
    for (owner, kind, x, y, _, _), count in there.items():
        if count:
            found.wrong.append(f"{count} objects {kind} of player {owner} at ({x}, {y}) are too many.")


def _asked(player: Player) -> Taker:
    return Taker(
        name=player.name,
        human=player.human,
        civilization=civilization(player.civilization),
        age=AGES.index(player.age),
        stock=(player.food, player.wood, player.gold, player.stone),
        population=player.population,
        stances=player.stances,
        without_buildings=switched(player.switched_off, "building"),
        without_technologies=switched(player.switched_off, "technology"),
    )


def _player(player: Player, taker: Taker, others: int) -> Iterator[str]:
    asked = _asked(player)
    pairs: dict[str, tuple[object, object]] = {
        "name": (asked.name, taker.name),
        "seat": (asked.human, taker.human),
        "civilization": (asked.civilization, taker.civilization),
        "age": (asked.age, taker.age),
        "stock": (asked.stock, taker.stock),
        "population limit": (asked.population, taker.population),
        "list of forbidden buildings": (sorted(asked.without_buildings), sorted(taker.without_buildings)),
        "list of forbidden technologies": (sorted(asked.without_technologies), sorted(taker.without_technologies)),
    }
    for name, (wanted, there) in pairs.items():
        if wanted != there:
            yield f"Player {player.number}: the {name} is not the original's."
    for other in range(others):
        if other != player.number - 1 and asked.stances[other] != taker.stances[other]:
            yield f"Player {player.number}: the stance to player {other + 1} is not the original's."


def compare(original: Original, written: Written) -> Comparison:
    """Compare every tile, object and player."""
    found = Comparison()
    if (original.width, original.height) != (written.size, written.size):
        found.wrong.append(f"The map is {written.size} wide, and should be {original.width}.")
        return found
    _ground(original, written, found)
    _things(original, written, found)
    if len(original.players) == len(written.players):
        for player, taker in zip(original.players, written.players, strict=True):
            found.wrong += _player(player, taker, len(original.players))
    else:
        found.wrong.append(f"There are {len(written.players)} players, and should be {len(original.players)}.")
    return found
