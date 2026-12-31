"""Writes a match as a scenario: an open map for eight, the goals of a battle, and the script."""

from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import DiplomacyState, VictoryCondition  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import scenario_file, scenario_goals, scenario_players
from crucible.battle import Battle, Player
from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.field import YOU, Field, Kind
from crucible.give.script import Start
from crucible.goals import CONQUER, KING, RAZE
from crucible.melee.pool import Pool
from crucible.melee.seen.plan import KING_KILLED, TOWN_CENTERS, TOWN_RAZED, Plan, starts_later
from crucible.melee.seen.script import ALL_FALL_AT, FIRST_FALLS_AT, KINGS_FALL_AT, script
from crucible.places import closed_to, closest_free, gift_spots
from scenarios.library import Scenario, Trigger, blank, new_trigger, saved

_GIFTS = 8  # places kept free for the units that a Boon gives you
_CASTLE = 2
_BARRACKS_AWAY = 14
_AWAY = (10, 18, 26)  # tiles from the first Town Center at which a second one is tried


def _diplomacy(scenario: Scenario, players: int) -> None:
    """Make you the ally of everyone, so that nobody attacks you. The computer players stay enemies."""
    for other in range(YOU + 1, players + 1):
        scenario.player_manager.players[PlayerId(YOU)].set_player_diplomacy(PlayerId(other), DiplomacyState.ALLY)
        scenario.player_manager.players[PlayerId(other)].set_player_diplomacy(PlayerId(YOU), DiplomacyState.ALLY)


def _spots(field: Field, player: int) -> list[tuple[int, int]]:
    """Give places for a second Town Center near a player's first one, on ground that was free at the start."""
    start = field.start(player)
    free = closed_to(field, start)
    found = [closest_free(free, field.size, start, Kind.TOWN_CENTER, away) for away in _AWAY]
    return [(int(each.x), int(each.y)) for each in found]


def _at(scenario: Scenario, second: int, name: str) -> Trigger:
    trigger = new_trigger(scenario, f"Seen: {name}")
    _ = trigger.new_condition.timer(timer=second)
    return trigger


def _ends(scenario: Scenario, field: Field, towns: Mapping[int, int]) -> None:
    """Take the King from some players. Make others a second Town Center, then take the first, then every one.

    The computer player may have built on a place by then, so several are tried. The report counts what came.
    """
    for player in KING_KILLED:
        trigger = _at(scenario, KINGS_FALL_AT, f"player {player} loses his King")
        _ = trigger.new_effect.kill_object(source_player=player, object_list_unit_id=UnitInfo.KING.ID)
    for player in TOWN_RAZED:
        made = _at(scenario, KINGS_FALL_AT, f"player {player} gets another Town Center")
        for x, y in _spots(field, player):
            _ = made.new_effect.create_object(
                object_list_unit_id=BuildingInfo.TOWN_CENTER.ID, source_player=player, location_x=x, location_y=y
            )
        first = _at(scenario, FIRST_FALLS_AT, f"player {player} loses his first Town Center")
        _ = first.new_effect.kill_object(source_player=player, selected_object_ids=[towns[player]])
        rest = _at(scenario, ALL_FALL_AT, f"player {player} loses every Town Center")
        _ = rest.new_effect.kill_object(source_player=player, selected_object_ids=[towns[player]])
        for number in TOWN_CENTERS:
            _ = rest.new_effect.kill_object(source_player=player, object_list_unit_id=number)


def _starts(field: Field, players: int) -> dict[int, list[tuple[int, int]]]:
    """Give each player the places where the units of his Boons stand, near his own Town Center."""
    found: dict[int, list[tuple[int, int]]] = {}
    for player in range(YOU, players + 1):
        town = field.start(player)
        found[player] = gift_spots(closed_to(field, town), field.size, town, _GIFTS)
    return found


def _barracks(scenario: Scenario, catalogue: Catalogue, pool: Pool, found: Plan, field: Field) -> None:
    """Give a Barracks to who is to lose Archery Range or Stable: without one neither is there before."""
    asks = {
        each.id
        for each in pool.modifiers
        if each.wild and any("Stable" in e.on for e in each.effects if e.do == "keep_off")
    }
    for player in sorted({each.player for each in found.given if each.id in asks and not each.withheld}):
        start = field.start(player)
        place = closest_free(closed_to(field, start), field.size, start, Kind.TOWN_CENTER, _BARRACKS_AWAY)
        _ = scenario.unit_manager.add_unit(
            PlayerId(player), unit_const=catalogue.things["Barracks"][0], x=place.x, y=place.y
        )


def write(catalogue: Catalogue, pool: Pool, found: Plan, path: Path) -> None:
    """Save the scenario of a plan. In a match of Boons the computer players do nothing, and there is no goal."""
    boons = found.kind == "boons"
    later = (Effect("start_age", value=_CASTLE),)
    players = tuple(
        Player(civ, number, later if starts_later(pool, found, number) else ())
        for number, civ in enumerate(found.civs, start=1)
    )
    battle = Battle(seed=found.mark, mark=found.mark, players=players, goal=CONQUER.id if boons else KING.id)
    field = battle.field()
    scenario = blank()
    scenario.map_manager.map_size = field.size
    scenario_file.ground_of(scenario, field)
    scenario_players.set_up(scenario, battle, field)
    _diplomacy(scenario, len(players))
    if boons:
        for number in battle.enemies():
            scenario.player_manager.players[PlayerId(number)].set_none_ai()
    kings, towns = scenario_file.objects(scenario, field)
    # Never by conquest: the match goes on until you leave it, so that all of it is read.
    scenario.option_manager.victory_condition = VictoryCondition.CUSTOM
    scenario.option_manager.lock_teams = True
    scenario.option_manager.allow_players_choose_teams = False
    _barracks(scenario, catalogue, pool, found, field)
    scenario.xs_manager.initialise_xs_trigger(insert_index=0)
    town = field.start(YOU)
    spots = gift_spots(closed_to(field, town), field.size, town, _GIFTS)
    starts: dict[int, Start] = dict.fromkeys(range(1, 9), spots)
    if boons:
        starts = dict(_starts(field, len(players)))
    scenario.xs_manager.add_script(xs_string=script(catalogue, pool, found, starts))
    if not boons:
        for goal in (KING, RAZE):
            scenario_goals.add(scenario, replace(battle, goal=goal.id), kings, towns)
        _ends(scenario, field, towns)
    scenario_file.defeat_triggers(scenario, len(players))
    saved(scenario, path)
