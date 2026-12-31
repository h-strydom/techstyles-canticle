"""Compares a scenario of Return of Rome with its original, so that nothing is lost without a word.

The scenario is read by `written`, and not by the library that wrote it. So any file can be compared, also one that
another converter made.
"""

from collections import Counter
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field

from ror_missions.cliffs import on_cliffs
from ror_missions.conversion import (
    civilization,
    left_out,
    new_object,
    new_terrain,
    object_change,
    switched,
    terrain_change,
)
from ror_missions.grid import on_grid
from ror_missions.ground import without_spots_of_road
from ror_missions.limits import check_limits
from ror_missions.originals import AGES, Object, Original, Player, colour_in_rome
from ror_missions.reach import Ground, changed_ways
from ror_missions.rocks import Spot, direction, looks
from ror_missions.undergrowth import FOLIAGE, TREES, left_bare
from ror_missions.written import Taker, Written

type _Place = tuple[int, int, float, float, float, float]

# What the marks of scenarios.rome say: custom, with a goal that nobody reaches. Triggers end the mission.
NO_VICTORY = (0, 10, 0, 0, 0, 0, 1, 4, 900, 9000)
WONDERS_COUNT = (0, 10, 0, 0, 0, 0, 1, 0, 900, 9000)  # The game counts a Wonder that stands, and triggers do the rest.
STATE = 2  # The library says that 7 and more hide an object, so every object gets the usual one.


@dataclass
class Comparison:
    """What is equal, what differs for a reason, and what is wrong."""

    tiles: int = 0
    kept: int = 0
    left_out: Counter[str] = field(default_factory=Counter)
    substitutes: Counter[str] = field(default_factory=Counter)
    notes: list[str] = field(default_factory=list)
    wrong: list[str] = field(default_factory=list)


def _ground(original: Original, written: Written, found: Comparison) -> None:
    wanted = without_spots_of_road(original.terrain, original.width)
    for tile, (old, new) in enumerate(zip(wanted, written.terrain, strict=True)):
        found.tiles += 1
        if old != original.terrain[tile]:
            found.substitutes[
                "terrain Road Stone is the ground around it: a small spot of it would show as clear paving"
            ] += 1
        place = f"({tile % original.width}, {tile // original.width})"
        change = terrain_change(old)
        if new == new_terrain(old):
            if change:
                found.substitutes[f"terrain {change}"] += 1
        else:
            found.wrong.append(f"Tile {place} is terrain {new}, and should be {new_terrain(old)}.")
        if original.heights[tile] != written.heights[tile]:
            found.wrong.append(f"Tile {place} has height {written.heights[tile]}, not {original.heights[tile]}.")


def _wanted(owner: int, thing: Object, kind: int, shown: Mapping[Spot, float]) -> _Place:
    return owner, kind, *on_grid(kind, thing.x, thing.y), thing.z, direction(thing, shown)


def _things(original: Original, written: Written, found: Comparison) -> None:
    for thing in original.ownerless:
        found.left_out[f"object of kind {thing.kind} is left out: its owner does not take part"] += 1
    there = Counter((each.owner, each.kind, each.x, each.y, each.z, each.rotation) for each in written.objects)
    owners = [(0, original.neutral), *((player.number, player.objects) for player in original.players)]
    shown = looks(thing for _, things in owners for thing in things)
    bare, high = left_bare(original), on_cliffs(original, FOLIAGE, TREES)
    for owner, things in owners:
        for at, thing in enumerate(things):
            change = object_change(thing.kind)
            if not owner and at in bare:
                why = "on a cliff as one sees it" if at in high else "so that units and buildings are easy to see"
                found.left_out[f"small plants and trees are left out {why}"] += 1
                continue
            if left_out(thing.kind):
                found.left_out[f"object {change}"] += 1
                continue
            if thing.state != STATE:
                name = f"object of kind {thing.kind} and state {thing.state}"
                found.substitutes[f"{name} has the usual state {STATE}: with 7 the game may hide it"] += 1
            if change:
                found.substitutes[f"object {change}"] += 1
            wanted = _wanted(owner, thing, new_object(thing.kind), shown)
            if there[wanted]:
                there[wanted] -= 1
                found.kept += 1
            else:
                found.wrong.append(f"Object {wanted[1]} of player {owner} at ({thing.x}, {thing.y}) is missing.")
    unusual = sum(each.state != STATE or each.inside != -1 for each in written.objects)
    if unusual:
        found.wrong.append(f"{unusual} objects have another state, or stand inside of others.")
    found.wrong += [
        f"{count} objects {kind} of player {owner} at ({x}, {y}) are too many."
        for (owner, kind, x, y, _, _), count in there.items()
        if count
    ]


def _asked(player: Player) -> Taker:
    return Taker(
        name=player.name,
        human=player.plays,
        civilization=civilization(player.civilization),
        buildings_of=civilization(player.civilization),
        age=AGES.index(player.age),
        stock=(player.food, player.wood, player.gold, player.stone),
        population=player.population,
        stances=player.stances,
        without_units=switched(player.switched_off, "units"),
        without_buildings=switched(player.switched_off, "buildings"),
        without_technologies=switched(player.switched_off, "technologies"),
        wins_with_allies=player.wins_with_allies,
    )


def _player(player: Player, taker: Taker, others: int) -> Iterator[str]:
    asked = _asked(player)
    pairs: dict[str, tuple[object, object]] = {
        "name": (asked.name, taker.name),
        "seat": (asked.human, taker.human),
        "civilization": (asked.civilization, taker.civilization),
        "look of the buildings": (asked.buildings_of, taker.buildings_of),
        "age": (asked.age, taker.age),
        "stock": (asked.stock, taker.stock),
        "allied victory": (asked.wins_with_allies, taker.wins_with_allies),
        "population limit": (asked.population, taker.population),
        "list of forbidden units": (sorted(asked.without_units), sorted(taker.without_units)),
        "list of forbidden buildings": (sorted(asked.without_buildings), sorted(taker.without_buildings)),
        "list of forbidden technologies": (sorted(asked.without_technologies), sorted(taker.without_technologies)),
    }
    for name, (wanted, there) in pairs.items():
        if wanted != there:
            yield f"Player {player.number}: the {name} is not the original's."
    for other in range(others):
        if other != player.number - 1 and asked.stances[other] != taker.stances[other]:
            yield f"Player {player.number}: the stance to player {other + 1} is not the original's."


def _rest(written: Written, triggers: int, victory: tuple[int, ...]) -> Iterator[str]:
    """Compare what the original does not have with what we always write."""
    if written.layers.strip(b"\xff"):
        yield "Some tiles have a second terrain on top."
    if written.victory != victory:
        yield f"The victory is {written.victory}, and should be {victory}."
    if written.triggers != triggers:
        yield f"There are {written.triggers} triggers, and should be {triggers}."


def _ways(original: Original, written: Written) -> list[str]:
    things = [*original.neutral, *(each for player in original.players for each in player.objects)]
    return changed_ways(
        Ground("original", original.width, original.terrain, [(each.kind, each.x, each.y) for each in things]),
        Ground("rome", written.size, written.terrain, [(each.kind, each.x, each.y) for each in written.objects]),
    )


def _owned(written: Written, player: int) -> set[int]:
    return {each.kind for each in written.objects if each.owner == player}


def compare(
    original: Original,
    written: Written,
    triggers: int = 0,
    victory: tuple[int, ...] = NO_VICTORY,
) -> Comparison:
    """Compare every tile, object and player, and count the triggers.

    Not compared: what the triggers do, texts, the AI scripts, and where the view starts.
    """
    found = Comparison()
    if (original.width, original.height) != (written.size, written.size):
        found.wrong.append(f"The map is {written.size} wide, and should be {original.width}.")
        return found
    _ground(original, written, found)
    _things(original, written, found)
    found.wrong += _rest(written, triggers, victory)
    for line in _ways(original, written):
        # Ships of Return of Rome sail over a beach. That is the game, and no mistake of ours.
        (found.notes if line.startswith("joined by ship") else found.wrong).append(line)
    if len(original.players) == len(written.players):
        for player, taker in zip(original.players, written.players, strict=True):
            if player.human and not player.plays:
                found.substitutes[
                    f"player {player.number} is a computer player, and not a person: only one person plays"
                ] += 1
            found.wrong += _player(player, taker, len(original.players))
            if taker.colour != colour_in_rome(player, original.players):
                found.wrong.append(f"Player {player.number}: the colour is {taker.colour}.")
            found.notes += [
                f"player {player.number}: switch {number} is off, and nobody knows what it means"
                for number in player.switched_off_unknown
            ]
            check = check_limits(player.switched_off, taker, _owned(written, player.number))
            found.wrong += [f"Player {player.number}: {line}" for line in check.wrong]
            found.notes += [f"player {player.number}: {line}" for line in check.notes]
    else:
        found.wrong.append(f"There are {len(written.players)} players, and should be {len(original.players)}.")
    return found
