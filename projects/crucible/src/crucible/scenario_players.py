"""Sets who plays in a scenario, and how they stand to each other."""

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.object_support import Civilization, StartingAge  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import ColorId, PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import DiplomacyState  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.objects.data_objects.player.player import AiType  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.battle import Battle, population_of
from crucible.field import YOU, Field
from scenarios.library import Scenario

# The game's names that differ from ours.
_RENAMED = {"Inca": "INCAS", "Maya": "MAYANS"}


# By the age that an effect names, 0 being the Dark Age. Of two the later one holds.
_AGES = (StartingAge.DARK_AGE, StartingAge.FEUDAL_AGE, StartingAge.CASTLE_AGE, StartingAge.IMPERIAL_AGE)


def library_civ(civ: str) -> Civilization:
    """Return a civilization of the library by its name on the card."""
    return Civilization[_RENAMED.get(civ, civ.upper())]


def set_up(scenario: Scenario, battle: Battle, field: Field) -> None:
    """Fill in every player. The colour follows the number, and the name is that of the card."""
    manager = scenario.player_manager
    manager.active_players = len(battle.players)
    stock = battle.resources()
    for number, each in enumerate(battle.players, start=YOU):
        player = manager.players[PlayerId(number)]
        player.civilization = library_civ(each.civ)
        player.architecture_set = library_civ(each.civ)
        player.human = number == YOU
        player.lock_civ = True
        player.starting_age = _AGES[max((int(e.value or 0) for e in each.effects if e.do == "start_age"), default=0)]
        player.population_cap = population_of(number)
        player.food, player.wood = stock["food"], stock["wood"]
        player.gold, player.stone = stock["gold"], stock["stone"]
        player.color = ColorId(number - 1)
        player.tribe_name = each.civ
        for other, them in enumerate(battle.players, start=YOU):
            if other != number:
                stance = DiplomacyState.ALLY if them.team == each.team else DiplomacyState.ENEMY
                player.set_player_diplomacy(PlayerId(other), stance)
        player.allied_victory = battle.teams.count(each.team) > 1
        first = next(thing for thing in field.things if thing.player == number)  # a short battle leaves no town
        player.initial_player_view_x, player.initial_player_view_y = int(first.x), int(first.y)
        if number != YOU:
            # The computer player that comes with the game, until ours takes its place (#4302 of the tracker).
            player.ai_type = AiType.STANDARD
            player.disabled_buildings = [BuildingInfo.WONDER.ID]
    if battle.short:
        for number in battle.enemies():
            manager.players[PlayerId(number)].set_none_ai()
