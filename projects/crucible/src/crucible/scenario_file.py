"""Writes a battle as a scenario of AoE2 DE."""

from collections.abc import Callable
from pathlib import Path

from AoE2ScenarioParser.datasets.trigger_lists import Operation, VictoryCondition  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import report, scenario_gifts, scenario_goals, scenario_players
from crucible.battle import Battle
from crucible.field import YOU, Field, Ground, Kind
from crucible.scenario_objects import OBJECTS, TERRAINS
from scenarios.library import Scenario, blank, new_trigger, saved
from scenarios.rome import Spot, lay, place


def ground_of(scenario: Scenario, field: Field) -> None:
    tiles = field.size * field.size
    ground = field.ground or bytes(tiles)
    lay(scenario, [int(TERRAINS[Ground(each)]) for each in ground], list(field.heights or bytes(tiles)))


def objects(scenario: Scenario, field: Field) -> tuple[dict[int, int], dict[int, int]]:
    """Put every object down. Return the numbers of the Kings and Town Centers by player."""
    kings: dict[int, int] = {}
    towns: dict[int, int] = {}
    for thing in field.things:
        height = field.heights[int(thing.y) * field.size + int(thing.x)] if field.heights else 0
        number = place(scenario, thing.player, OBJECTS[thing.kind], Spot(thing.x, thing.y, height))
        if thing.kind is Kind.KING:
            kings[thing.player] = number
        elif thing.kind is Kind.TOWN_CENTER:
            towns[thing.player] = number
    return kings, towns


def defeat_triggers(scenario: Scenario, players: int) -> None:
    """Let the game's own condition "player defeated" set a variable for each player, which the script reads."""
    for variable in range(players):
        number = variable + YOU
        trigger = new_trigger(scenario, f"Crucible: player {number} is defeated")
        _ = trigger.new_condition.player_defeated(source_player=number)
        _ = trigger.new_effect.change_variable(quantity=1, operation=Operation.SET, variable=variable)


type Probe = Callable[[Scenario, Field], None]


def write(battle: Battle, path: Path, probe: Probe | None = None) -> None:
    """Save the scenario of a battle. A file that stands there is replaced in one step.

    `probe` adds what the test bench reads. It takes the place of the report, as a scenario has one result file.
    """
    field = battle.field()
    scenario = blank()
    scenario.map_manager.map_size = field.size
    ground_of(scenario, field)
    scenario_players.set_up(scenario, battle, field)
    kings, towns = objects(scenario, field)
    scenario.option_manager.victory_condition = VictoryCondition.CONQUEST
    scenario.option_manager.lock_teams = True
    scenario.option_manager.allow_players_choose_teams = False
    scenario.xs_manager.initialise_xs_trigger(insert_index=0)
    if not probe:
        scenario.xs_manager.add_script(xs_string=report.script(battle.mark, battle.teams))
    scenario_gifts.add(scenario, battle, field)
    scenario_goals.add(scenario, battle, kings, towns)
    defeat_triggers(scenario, len(battle.players))
    if probe:
        probe(scenario, field)
    part = path.with_name(f"{path.stem}-new{path.suffix}")
    try:
        saved(scenario, part)
        _ = part.replace(path)
    finally:
        part.unlink(missing_ok=True)
