"""Ends a mission that needs a Transport when the last one is gone, but only where nothing can win any more.

The owner accepts such a defeat where it is certain (rules/README.md, "Losing something that you need"). These are the
missions in which nobody of yours can build a Dock. stranded.json names per mission what must still be crossed to:
`carry` a thing and a tile where it must go, or `reach` the things that somebody of yours must stand by. With
`priests` a Priest of yours could bring you another Transport, or somebody who builds one. Where the triggers cannot be
sure, and `say` is set, you are only told that you have no Transport.
"""

import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from typing import NotRequired, TypedDict, cast

from ror_missions.conversion import new_object, new_terrain
from ror_missions.cover import Area, Tile, cover
from ror_missions.ending import Reader
from ror_missions.goals import enemies, label, you
from ror_missions.ground import without_spots_of_road
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from ror_missions.our_words import defeat_after_words, message_to
from ror_missions.reach import Ground, pieces
from ror_missions.seeing import CIVILIAN, MILITARY, PRIEST_GROUP
from ror_missions.shores import WARSHIPS
from scenarios.library import Scenario, Trigger, new_trigger

LOST = "You have no Transport left. The mission is lost."
NONE_LEFT = "You have no Transport left."
CAPTURED_FROM_A_SHIP = 5  # Tiles from water within which we do not rule out that a ship takes a thing. A guess.
NOBODYS_TO_TAKE = frozenset({"Artifact", "Ruins"})
LATER = 3  # Seconds. The loss has switched the bare words off by then.


class _Needs(TypedDict):
    carry: NotRequired[list[list[int]]]  # The thing, and a tile where it must go.
    reach: NotRequired[list[list[int]]]
    priests: NotRequired[bool]
    say: NotRequired[bool]


@cache
def _table() -> dict[str, _Needs]:
    text = files("ror_missions").joinpath("stranded.json").read_text(encoding="utf-8")
    return cast("dict[str, _Needs]", json.loads(text))


@dataclass(frozen=True)
class _Lands:
    """The ground without anything on it, so that two lands are apart for sure."""

    walking: dict[Tile, int]  # The number of the land of each tile, and a negative one where nobody walks.
    sailing: dict[Tile, int]

    def tiles(self, land: int) -> set[Tile]:
        return {tile for tile, number in self.walking.items() if number == land}

    def water(self) -> set[Tile]:
        return {tile for tile, number in self.walking.items() if number < 0}

    def impassable(self) -> set[Tile]:
        return {tile for tile in self.water() if self.sailing[tile] < 0}

    def near_water(self, thing: Object) -> bool:
        return any(
            (x + 0.5 - thing.x) ** 2 + (y + 0.5 - thing.y) ** 2 <= CAPTURED_FROM_A_SHIP**2
            for (x, y), number in self.sailing.items()
            if number >= 0
        )


def _lands(original: Original) -> _Lands:
    width = original.width
    terrain = bytes(new_terrain(kind) for kind in without_spots_of_road(original.terrain, width))
    ground = Ground("rome", width, terrain, [])
    tiles = [(x, y) for y in range(width) for x in range(width)]
    return _Lands(
        dict(zip(tiles, pieces(ground, "foot"), strict=True)), dict(zip(tiles, pieces(ground, "ship"), strict=True))
    )


def _at(original: Original, spot: list[int]) -> Object:
    everything = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    (found,) = (thing for thing in everything if [int(thing.x), int(thing.y)] == spot and _wanted(thing))
    return found


def _wanted(thing: Object) -> bool:
    return object_name(thing.kind) in NOBODYS_TO_TAKE | {"War Chest", "Chieftain"}


@dataclass
class _Writer:
    scenario: Scenario
    reader: Reader
    original: Original
    needs: _Needs

    def _gone(self, things: Iterable[Object]) -> list[Callable[[Trigger], object]]:
        return [step for thing in things for step in self.reader.lost("", thing).steps]

    def transports(self) -> list[Callable[[Trigger], object]]:
        mine = (*you(self.original).objects, *self.original.neutral)
        return self._gone(thing for thing in mine if "Transport" in object_name(thing.kind))

    def others_gone(self, things: list[Object], lands: _Lands) -> list[Callable[[Trigger], object]]:
        """Ask also for the end of all else that could still get you across, or take a thing from the water."""
        mine = you(self.original).objects
        names = set[str]()
        if any(object_name(t.kind) in NOBODYS_TO_TAKE and lands.near_water(t) for t in things):
            names |= WARSHIPS | {"Juggernaught"}
        if self.needs.get("priests"):
            names |= {"Priest"}
        return self._gone(thing for thing in mine if object_name(thing.kind) in names)

    def trigger(self, what: str, steps: Iterable[Callable[[Trigger], object]]) -> Trigger:
        made = new_trigger(self.scenario, what)
        for step in steps:
            _ = step(made)
        return made

    def nothing_of_yours(self, made: Trigger, areas: list[Area], taken: Object | None) -> None:
        person = you(self.original).number
        kinds: list[dict[str, int]] = [{"object_type": CIVILIAN}, {"object_type": MILITARY}]
        kinds.append({"object_group": PRIEST_GROUP})
        if taken and object_name(taken.kind) == "Artifact":
            kinds.append({"object_list": new_object(taken.kind)})
        for x1, x2, y1, y2 in areas:
            for kind in kinds:
                _ = made.new_condition.own_fewer_objects(
                    quantity=0, source_player=person, area_x1=x1, area_y1=y1, area_x2=x2, area_y2=y2, **kind
                )

    def lies_in(self, thing: Object, area: Area) -> Callable[[Trigger], object]:
        number, (x1, x2, y1, y2) = self.reader.number(thing), area
        return lambda made: made.new_condition.bring_object_to_area(
            unit_object=number, area_x1=x1, area_y1=y1, area_x2=x2, area_y2=y2
        )


def _name(foe: str) -> str:
    return f"{foe} wins: you have no Transport left"


def _carried(writer: _Writer, lands: _Lands, foe: str) -> list[Trigger]:
    """Lose when the thing is not yet on the land where it must go."""
    spot, (x, y) = writer.needs.get("carry", [])
    thing, goal = _at(writer.original, spot), lands.walking[x, y]
    elsewhere = {tile for tile, number in lands.walking.items() if number >= 0 and number != goal}
    steps = [*writer.transports(), *writer.others_gone([thing], lands)]
    return [
        writer.trigger(_name(foe), [*steps, writer.lies_in(thing, area)])
        for area in cover(elsewhere, elsewhere | lands.water())
    ]


def _reached(writer: _Writer, lands: _Lands, foe: str) -> tuple[list[Trigger], list[Trigger]]:
    """Lose when a land with something that you need has nothing of yours. Return the losses and what starts them."""
    things = [_at(writer.original, spot) for spot in writer.needs.get("reach", [])]
    by_land: dict[int, list[Object]] = {}
    for thing in things:
        by_land.setdefault(lands.walking[int(thing.x), int(thing.y)], []).append(thing)
    told, starts = list[Trigger](), list[Trigger]()
    for land, there in sorted(by_land.items()):
        tiles = lands.tiles(land)
        steps = [*writer.transports(), *writer.others_gone(there, lands)]
        lost = writer.trigger(_name(foe), steps)
        writer.nothing_of_yours(lost, cover(tiles, tiles | lands.impassable()), there[0])
        if object_name(there[0].kind) == "Ruins":
            _ = lost.new_condition.own_fewer_objects(
                quantity=len(things) - 1,
                source_player=you(writer.original).number,
                object_list=new_object(there[0].kind),
            )
        told.append(lost)
        if object_name(there[0].kind) != "Artifact":
            continue
        # An Artifact can have been carried off, so one must still lie there.
        lost.enabled = False
        for thing in there:
            for area in cover(tiles, tiles | lands.water()):
                start = writer.trigger("one still lies where no Transport goes", [*steps, writer.lies_in(thing, area)])
                _ = start.new_effect.activate_trigger(trigger_id=lost.trigger_id)
                starts.append(start)
    return told, starts


def _only_said(writer: _Writer) -> Trigger:
    later = new_trigger(writer.scenario, "Says that no Transport is left")
    later.enabled = False
    _ = later.new_condition.timer(timer=LATER)
    message_to(later, you(writer.original).number, NONE_LEFT)
    first = writer.trigger("no Transport is left", writer.transports())
    _ = first.new_effect.activate_trigger(trigger_id=later.trigger_id)
    return later


def write(scenario: Scenario, reader: Reader, original: Original, mission: str) -> None:
    """Add the defeat without a Transport to a mission that has one."""
    if (needs := _table().get(mission)) is None:
        return
    writer = _Writer(scenario, reader, original, needs)
    lands, foe = _lands(original), (enemies(original) or list(original.players[1:]))[0]
    told, starts = _reached(writer, lands, label(foe))
    if "carry" in needs:
        told += _carried(writer, lands, label(foe))
    bare = [_only_said(writer)] if needs.get("say") else []
    for lost in told:
        _ = lost.new_effect.declare_victory(source_player=foe.number, enabled=1)
    defeat_after_words(scenario, you(original).number, told, LOST, also_off=[*starts, *bare])
