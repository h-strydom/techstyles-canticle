"""Writes a battle as a scenario of AoE2 DE."""

from collections.abc import Callable, Sequence
from pathlib import Path

from AoE2ScenarioParser.datasets.trigger_lists import Operation, VictoryCondition  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import (
    explored,
    income,
    lore,
    relic_monk,
    report,
    scenario_biomes,
    scenario_gifts,
    scenario_goals,
    scenario_players,
)
from crucible.battle import COMPUTER_POPULATION, POPULATION, Battle
from crucible.civs import load as catalogue
from crucible.field import YOU, Field, Ground, Kind
from crucible.give.floor import further
from crucible.goals import KING
from crucible.scenario_objects import CLIFFS, LOOKS, look
from crucible.sites import place as site_places
from crucible.sites import triggers
from crucible.sites.data import SITES
from scenarios.library import Scenario, blank, new_trigger, saved
from scenarios.rome import Spot, lay, place


def ground_of(scenario: Scenario, field: Field) -> None:
    tiles = field.size * field.size
    ground = field.ground or bytes(tiles)
    looks = scenario_biomes.terrains(field.biome)
    lay(scenario, [int(looks[Ground(each)]) for each in ground], list(field.heights or bytes(tiles)))


def objects(scenario: Scenario, field: Field) -> tuple[dict[int, int], dict[int, int]]:
    """Put every object down. Return the numbers of the Kings and Town Centers by player."""
    looks = scenario_biomes.objects(field.biome)
    kings: dict[int, int] = {}
    towns: dict[int, int] = {}
    for thing in field.things:
        if thing.kind is Kind.SITE:  # put down with its triggers (`sites/triggers.py`)
            continue
        height = field.heights[int(thing.y) * field.size + int(thing.x)] if field.heights else 0
        const, frame = looks[thing.kind], thing.frame
        if thing.kind is Kind.CLIFF:
            const = CLIFFS.get(frame, const)
        elif const in LOOKS:
            const, frame = look(const, thing.x, thing.y)
        number = place(scenario, thing.player, const, Spot(thing.x, thing.y, height, frame))
        if thing.kind is Kind.KING:
            kings[thing.player] = number
        elif thing.kind is Kind.TOWN_CENTER:
            _ = towns.setdefault(thing.player, number)  # the one at home stands first
    return kings, towns


def defeat_triggers(scenario: Scenario, players: int) -> None:
    """Let the game's own condition "player defeated" set a variable for each player, which the script reads."""
    for variable in range(players):
        number = variable + YOU
        trigger = new_trigger(scenario, f"Crucible: player {number} is defeated")
        _ = trigger.new_condition.player_defeated(source_player=number)
        _ = trigger.new_effect.change_variable(quantity=1, operation=Operation.SET, variable=variable)


def _cuts(battle: Battle, field: Field) -> list[float]:
    """Give each player's factor on the Villagers' food price when he holds that ruin, within the cap."""
    ruin = next((SITES[t.frame].cut for t in field.things if t.kind is Kind.SITE and SITES[t.frame].cut), 0.0)
    if not ruin:
        return []
    shipped = catalogue.shipped()
    gifts = scenario_gifts.gifts_of(shipped, battle)
    return [
        further(
            shipped,
            ruin,
            gifts[number],
            (battle.players[number - YOU].civ, scenario_gifts.team_of(battle, number)),
            player=number == YOU,
        )
        for number in range(YOU, len(battle.players) + YOU)
    ]


type Probe = Callable[[Scenario, Field], None]


def write(
    battle: Battle, path: Path, probe: Probe | None = None, *, also: Probe | None = None, sites: Sequence[int] = ()
) -> None:
    """Save the scenario of a battle. A file that stands there is replaced in one step.

    `probe` adds what the test bench reads. It takes the place of the report, as a scenario has one result file.
    `also` adds what only a test match has, beside the report. `sites` are numbers in `sites/data.py` of the monument
    and ruins to put on the map.
    """
    field = site_places.on(battle.field(), sites)
    scenario = blank()
    scenario.map_manager.map_size = field.size
    ground_of(scenario, field)
    scenario_players.set_up(scenario, battle, field)
    kings_of, towns = objects(scenario, field)
    scenario.option_manager.victory_condition = VictoryCondition.CONQUEST
    scenario.option_manager.lock_teams = True
    scenario.option_manager.allow_players_choose_teams = False
    scenario.xs_manager.initialise_xs_trigger(insert_index=0)
    if not probe:
        kings = battle.king_bonus if battle.goal == KING.id else None
        limits = (POPULATION, COMPUTER_POPULATION)
        scenario.xs_manager.add_script(xs_string=report.script(battle.mark, battle.teams, kings, limits))
    scenario_gifts.add(scenario, battle, field)
    scenario_goals.add(scenario, battle, kings_of, towns)
    relic_monk.add(scenario, battle)
    income.add(scenario, battle)
    explored.add(scenario, battle, field)
    lore.add(scenario, battle)
    defeat_triggers(scenario, len(battle.players))
    civs = [each.civ for each in battle.players]
    triggers.add(scenario, field, civs, cuts=_cuts(battle, field))
    for each in (probe, also):
        if each:
            each(scenario, field)
    part = path.with_name(f"{path.stem}-new{path.suffix}")
    try:
        saved(scenario, part)
        _ = part.replace(path)
    finally:
        part.unlink(missing_ok=True)
