"""The sites as objects and triggers of a scenario: who holds each, and what the players are told.

A player takes a site when he has a soldier at it, no enemy has one there, and it is not already his or an ally's.
It stays his when he leaves. The flag stays Gaia's and takes his colour, so that it keeps nobody alive and dies with
nobody. A player who is defeated or gone takes nothing, and what one who is gone has standing at a site is cleared
away, so that another can take it. The words stand over the site, and a line in the middle of the screen says when it
changes hands. Nothing goes to the chat.
"""

from collections.abc import Sequence

from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerColorId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import Comparison, ObjectType, Operation  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.field import YOU, Field, Kind, Thing
from crucible.sites import script
from crucible.sites.data import SITES, Site
from scenarios.library import Scenario, Trigger, new_trigger
from scenarios.rome import Spot, place

FIRST_VARIABLE = script.FIRST_VARIABLE
REACH = 4  # tiles from the middle of a site within which a soldier counts
SHOWN = 10  # seconds that a line stays
MIDDLE = 1  # of the screen; the panel is at the top without it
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
    """Say what a holder gets, when the cap may leave a player less than the ruin says."""
    return site.words if not site.cut or cut == site.cut else f"up to {site.words}"


def _caption(site: Site, cuts: Sequence[float]) -> str:
    return next((said for each in cuts if (said := _words(site, each)) != site.words), site.words)


def _set_up(scenario: Scenario, site: Site, caption: str, mark: int, flag: int) -> None:
    trigger = new_trigger(scenario, f"Crucible: {site.id} stands")
    _ = trigger.new_effect.change_object_caption(selected_object_ids=[mark], source_player=0, message=caption)  # pyright: ignore[reportUnknownVariableType] untyped in the parser
    for each in (mark, flag):
        _ = trigger.new_effect.disable_unit_attackable(selected_object_ids=[each], source_player=0)
        _ = trigger.new_effect.disable_unit_targeting(selected_object_ids=[each], source_player=0)


def _say(trigger: Trigger, message: str) -> None:
    _ = trigger.new_effect.display_instructions(
        source_player=0, display_time=SHOWN, message=message, instruction_panel_position=MIDDLE
    )


def _colour(trigger: Trigger, flag: int, colour: int) -> None:
    _ = trigger.new_effect.change_object_player_color(selected_object_ids=[flag], source_player=0, player_color=colour)


def _is(trigger: Trigger, variable: int, value: int, *, holds: bool = True) -> None:
    _ = trigger.new_condition.variable_value(
        variable=variable, quantity=value, comparison=Comparison.EQUAL, inverted=int(not holds)
    )


def _takes(
    scenario: Scenario, spot: tuple[int, Site, Thing, int], player: int, teams: Sequence[int], line: str
) -> None:
    number, site, thing, flag = spot
    variable = FIRST_VARIABLE + number
    trigger = new_trigger(scenario, f"Crucible: player {player} takes {site.id} {number}")
    trigger.looping = True
    # The men of one who is out may still stand there, and are not to take it over and over.
    _is(trigger, player - YOU, 1, holds=False)
    _is(trigger, script.FIRST_GONE + player - YOU, 1, holds=False)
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
            _is(trigger, variable, other, holds=False)
    _ = trigger.new_effect.change_variable(variable=variable, quantity=player, operation=Operation.SET)
    _colour(trigger, flag, player)
    _say(trigger, line)


def _falls(scenario: Scenario, spot: tuple[int, Site, Thing, int], player: int, name: str) -> None:
    number, site, _, flag = spot
    variable = FIRST_VARIABLE + number
    for way in ("falling", "leaving"):
        trigger = new_trigger(scenario, f"Crucible: player {player} loses {site.id} {number} by {way}")
        trigger.looping = True
        _is(trigger, variable, player)
        if way == "falling":
            _ = trigger.new_condition.player_defeated(source_player=player)
        else:
            _is(trigger, script.FIRST_GONE + player - YOU, 1)
        _ = trigger.new_effect.change_variable(variable=variable, quantity=0, operation=Operation.SET)
        _colour(trigger, flag, PlayerColorId.GRAY)
        _say(trigger, f"{site.words}: {name} is out, nobody holds it")


def _clears(scenario: Scenario, spot: tuple[int, Site, Thing, int], player: int) -> None:
    number, site, thing, _ = spot
    trigger = new_trigger(scenario, f"Crucible: clear {site.id} {number} of player {player}, who is gone")
    trigger.looping = True
    _is(trigger, script.FIRST_GONE + player - YOU, 1)
    _ = trigger.new_condition.objects_in_area(
        quantity=1, source_player=player, object_type=ObjectType.MILITARY, **_area(thing)
    )
    _ = trigger.new_effect.remove_object(source_player=player, object_type=ObjectType.MILITARY, **_area(thing))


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
            _clears(scenario, (number, site, thing, flag), player)
    scenario.xs_manager.add_script(xs_string=script.script([each.frame for each in found], len(names), cuts))
