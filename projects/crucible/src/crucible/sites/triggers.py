"""The sites as objects and triggers of a scenario: who holds each, and what the players are told.

A player takes a site when he has a soldier at it, no enemy has one there, and it is not already his or an ally's.
It stays his when he leaves. The words stand over the site, and a line in the middle of the screen says when it
changes hands. Nothing goes to the chat.
"""

from collections.abc import Sequence

from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import Comparison, ObjectType, Operation  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.field import YOU, Field, Kind, Thing
from crucible.sites import script
from crucible.sites.data import SITES, Site
from scenarios.library import Scenario, new_trigger
from scenarios.rome import Spot, place

FIRST_VARIABLE = script.FIRST_VARIABLE
REACH = 4  # tiles from the middle of a site within which a soldier counts
SHOWN = 10  # seconds that a line stays
# Not yet seen in the game.
MARKS = {True: OtherInfo.STATUE_COLUMN.ID, False: OtherInfo.ROMAN_RUINS.ID}
FLAG = OtherInfo.FLAG_A.ID


def _sites(field: Field) -> list[Thing]:
    return [thing for thing in field.things if thing.kind is Kind.SITE]


def _at(scenario: Scenario, field: Field, thing: Thing, const: int, aside: float) -> int:
    x, y = thing.x + aside, thing.y + aside
    height = field.heights[int(y) * field.size + int(x)] if field.heights else 0
    return place(scenario, 0, const, Spot(x, y, height, 0))


def _area(site: Thing) -> dict[str, int]:
    x, y = int(site.x), int(site.y)
    return {"area_x1": x - REACH, "area_y1": y - REACH, "area_x2": x + REACH - 1, "area_y2": y + REACH - 1}


def _words(site: Site, cut: float) -> str:
    """Say what a holder gets, when the cap leaves a player less than the ruin says."""
    if not site.cut or cut == site.cut:
        return site.words
    return f"-{round((1 - cut) * 100)}% food cost: Villagers"


def _caption(site: Site, cuts: Sequence[float]) -> str:
    return f"up to {site.words}" if any(_words(site, each) != site.words for each in cuts) else site.words


def _set_up(scenario: Scenario, site: Site, caption: str, mark: int, flag: int) -> None:
    trigger = new_trigger(scenario, f"Crucible: {site.id} stands")
    _ = trigger.new_effect.change_object_caption(selected_object_ids=[mark], source_player=0, message=caption)  # pyright: ignore[reportUnknownVariableType] untyped in the parser
    for each in (mark, flag):
        _ = trigger.new_effect.disable_unit_attackable(selected_object_ids=[each], source_player=0)
        _ = trigger.new_effect.disable_unit_targeting(selected_object_ids=[each], source_player=0)


def _takes(
    scenario: Scenario, spot: tuple[int, Site, Thing, int], player: int, teams: Sequence[int], line: str
) -> None:
    number, site, thing, flag = spot
    variable = FIRST_VARIABLE + number
    trigger = new_trigger(scenario, f"Crucible: player {player} takes {site.id} {number}")
    trigger.looping = True
    for other, team in enumerate(teams, start=YOU):
        friend = team == teams[player - YOU]
        if other == player or not friend:
            _ = trigger.new_condition.objects_in_area(
                quantity=1,
                source_player=other,
                object_type=ObjectType.MILITARY,
                inverted=int(not friend),
                **_area(thing),
            )
        if friend:
            _ = trigger.new_condition.variable_value(
                variable=variable, quantity=other, comparison=Comparison.EQUAL, inverted=1
            )
    _ = trigger.new_effect.change_variable(variable=variable, quantity=player, operation=Operation.SET)
    for before in (0, *range(YOU, len(teams) + YOU)):
        if before != player:
            _ = trigger.new_effect.change_ownership(
                selected_object_ids=[flag], source_player=before, target_player=player
            )
    _ = trigger.new_effect.display_instructions(source_player=0, display_time=SHOWN, message=line)


def _falls(scenario: Scenario, spot: tuple[int, Site, Thing, int], player: int, name: str) -> None:
    number, site, _, flag = spot
    variable = FIRST_VARIABLE + number
    trigger = new_trigger(scenario, f"Crucible: player {player} loses {site.id} {number} by falling")
    trigger.looping = True
    _ = trigger.new_condition.variable_value(variable=variable, quantity=player, comparison=Comparison.EQUAL)
    _ = trigger.new_condition.player_defeated(source_player=player)
    _ = trigger.new_effect.change_variable(variable=variable, quantity=0, operation=Operation.SET)
    _ = trigger.new_effect.change_ownership(selected_object_ids=[flag], source_player=player, target_player=0)
    _ = trigger.new_effect.display_instructions(
        source_player=0, display_time=SHOWN, message=f"{site.words}: {name} is out, nobody holds it"
    )


def add(scenario: Scenario, field: Field, names: Sequence[str], *, cuts: Sequence[float] = ()) -> None:
    """Put the sites of the map down with their triggers and their script. The scripts need their trigger already.

    `cuts` are those of `script.script`.
    """
    found = _sites(field)
    if not found:
        return
    teams = field.teams or field.players()
    for number, thing in enumerate(found):
        site = SITES[thing.frame]
        mark = _at(scenario, field, thing, MARKS[site.monument], 0)
        flag = _at(scenario, field, thing, FLAG, 1)
        of_each = cuts or (site.cut,) * len(names)
        _set_up(scenario, site, _caption(site, of_each), mark, flag)
        for player, name in enumerate(names, start=YOU):
            line = f"{_words(site, of_each[player - YOU])}: {name} holds it now"
            _takes(scenario, (number, site, thing, flag), player, teams, line)
            _falls(scenario, (number, site, thing, flag), player, name)
    scenario.xs_manager.add_script(xs_string=script.script([each.frame for each in found], len(names), cuts))
