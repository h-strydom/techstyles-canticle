"""Writes a battle as a scenario of AoE2 DE."""

from pathlib import Path

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.object_support import Civilization, StartingAge  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.terrains import TerrainId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import DiplomacyState, Operation, VictoryCondition  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import report
from crucible.battle import CIVILIZATIONS, POPULATION, RESOURCES, Battle
from crucible.civs.load import load
from crucible.field import ENEMY, PLAYERS, YOU, Field, Kind
from crucible.give.commands import of_versions
from crucible.give.scenario import add as add_pieces
from scenarios.library import Scenario, blank, new_trigger, saved
from scenarios.rome import Spot, lay, place

GIFTS_AWAY = 3  # tiles from your Town Center to where gifts stand. No map is checked for it yet.

OBJECTS: dict[Kind, int] = {
    Kind.TOWN_CENTER: BuildingInfo.TOWN_CENTER.ID,
    Kind.HOUSE: BuildingInfo.HOUSE.ID,
    Kind.BARRACKS: BuildingInfo.BARRACKS.ID,
    Kind.VILLAGER: UnitInfo.VILLAGER_MALE.ID,
    Kind.SCOUT: UnitInfo.SCOUT_CAVALRY.ID,
    Kind.MILITIA: UnitInfo.MILITIA.ID,
    Kind.TREE: OtherInfo.TREE_OAK.ID,
    Kind.GOLD: OtherInfo.GOLD_MINE.ID,
    Kind.STONE: OtherInfo.STONE_MINE.ID,
    Kind.BERRIES: OtherInfo.FORAGE_BUSH.ID,
    Kind.SHEEP: UnitInfo.SHEEP.ID,
    Kind.DEER: UnitInfo.DEER.ID,
    Kind.BOAR: UnitInfo.WILD_BOAR.ID,
}


def _ground(scenario: Scenario, field: Field) -> None:
    forest = {(int(thing.x), int(thing.y)) for thing in field.things if thing.kind is Kind.TREE}
    terrain = [
        int(TerrainId.FOREST_OAK if (x, y) in forest else TerrainId.GRASS_1)
        for y in range(field.size)
        for x in range(field.size)
    ]
    lay(scenario, terrain, [0] * len(terrain))


def _players(scenario: Scenario, battle: Battle, field: Field) -> None:
    manager = scenario.player_manager
    manager.active_players = len(PLAYERS)
    for number in PLAYERS:
        player = manager.players[PlayerId(number)]
        player.civilization = Civilization[CIVILIZATIONS[number]]
        player.architecture_set = Civilization[CIVILIZATIONS[number]]
        player.human = number == YOU
        player.lock_civ = True
        player.starting_age = StartingAge.DARK_AGE
        player.population_cap = POPULATION
        player.food, player.wood = RESOURCES["food"], RESOURCES["wood"]
        player.gold, player.stone = RESOURCES["gold"], RESOURCES["stone"]
        player.set_player_diplomacy(PlayerId(ENEMY if number == YOU else YOU), DiplomacyState.ENEMY)
        first = next(thing for thing in field.things if thing.player == number)
        player.initial_player_view_x, player.initial_player_view_y = int(first.x), int(first.y)
    if battle.short:
        manager.players[PlayerId(ENEMY)].set_none_ai()


def _defeats(scenario: Scenario) -> None:
    """Let the game's own condition "player defeated" set a variable for each player, which the script reads."""
    for variable, number in enumerate(PLAYERS):
        trigger = new_trigger(scenario, f"Crucible: player {number} is defeated")
        _ = trigger.new_condition.player_defeated(source_player=number)
        _ = trigger.new_effect.change_variable(quantity=1, operation=Operation.SET, variable=variable)


def write(battle: Battle, path: Path) -> None:
    """Save the scenario of a battle. A file that stands there is replaced in one step."""
    field = battle.field()
    scenario = blank()
    scenario.map_manager.map_size = field.size
    _ground(scenario, field)
    _players(scenario, battle, field)
    for thing in field.things:
        _ = place(scenario, thing.player, OBJECTS[thing.kind], Spot(thing.x, thing.y))
    scenario.option_manager.victory_condition = VictoryCondition.CONQUEST
    scenario.option_manager.lock_teams = True
    scenario.xs_manager.initialise_xs_trigger(insert_index=0)
    scenario.xs_manager.add_script(xs_string=report.script(battle.mark))
    start = field.start(YOU)
    gifts = {YOU: of_versions(load(), battle.pieces)} if battle.pieces else {}
    add_pieces(scenario, gifts, {YOU: (int(start.x) + GIFTS_AWAY, int(start.y) + GIFTS_AWAY)})
    _defeats(scenario)
    part = path.with_name(f"{path.stem}-new{path.suffix}")
    try:
        saved(scenario, part)
        _ = part.replace(path)
    finally:
        part.unlink(missing_ok=True)
