"""The goal of a battle as triggers, and the words of it in the game.

A player who loses what the goal names is out. For the King that is everyone, you too, and else every enemy. He counts
as defeated, and a moment later everything of his is taken away, again and again, because units step out of a building
that falls. The game's own conquest then ends the match. Relics and Wonders do not count in conquest.
"""

from collections.abc import Mapping

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import Comparison, Operation, PanelLocation  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.battle import Battle
from crucible.field import YOU
from crucible.goals import GOALS, KING, RAZE
from crucible.king import NOBODY, VARIABLE
from scenarios.library import Scenario, new_line, new_trigger

# Seconds until what a fallen player left is cleared. The game adds what is cleared to your count of destroyed value.
CLEARED_AFTER = 3
SHOWN_FOR = 10  # seconds that the line about a taken King stays


def _taken(battle: Battle, killer: int, owner: int) -> str:
    """Say who took whose King, with the names of the civilizations."""
    who = "You" if killer == YOU else f"The {battle.players[killer - 1].civ}"
    return f"{who} have taken the King of the {battle.players[owner - 1].civ}"


def _lines(scenario: Scenario, battle: Battle) -> None:
    """Show in the middle of the screen who took whose King, once the script has said who it was."""
    for owner in battle.enemies():
        for killer in range(YOU, len(battle.players) + YOU):
            if killer == owner:
                continue
            trigger = new_trigger(scenario, f"Crucible: player {killer} took the King of player {owner}")
            _ = trigger.new_condition.variable_value(
                quantity=killer, variable=VARIABLE + owner - YOU, comparison=Comparison.EQUAL
            )
            _ = trigger.new_effect.display_instructions(
                source_player=killer,
                message=_taken(battle, killer, owner),
                display_time=SHOWN_FOR,
                instruction_panel_position=PanelLocation.BOTTOM,  # the one nearest the centre of the screen
            )
        trigger = new_trigger(scenario, f"Crucible: nobody took the King of player {owner}")
        _ = trigger.new_condition.variable_value(
            quantity=NOBODY, variable=VARIABLE + owner - YOU, comparison=Comparison.EQUAL
        )
        _ = trigger.new_effect.display_instructions(
            source_player=owner,
            message=f"The King of the {battle.players[owner - 1].civ} is gone. Nobody is named, so nobody gets a bonus",
            display_time=SHOWN_FOR,
            instruction_panel_position=PanelLocation.BOTTOM,
        )


def add(scenario: Scenario, battle: Battle, kings: Mapping[int, int], towns: Mapping[int, int]) -> None:
    """Add the triggers. `kings` and `towns` hold the number of each player's King and first Town Center."""
    goal = GOALS[battle.goal]
    words = f"{goal.name}: {goal.text}"
    scenario.message_manager.instructions = words
    new_line(scenario, words)
    if goal not in (KING, RAZE):
        return
    if goal is KING and battle.king_bonus.line:
        _lines(scenario, battle)
    for player in battle.everyone() if goal is KING else battle.enemies():
        trigger = new_trigger(scenario, f"Crucible: player {player} is out")
        if goal is KING:
            _ = trigger.new_condition.destroy_object(unit_object=kings[player])
        else:
            # The first one has to have fallen too: whether the count knows every age's Town Center is not seen.
            _ = trigger.new_condition.destroy_object(unit_object=towns[player])
            _ = trigger.new_condition.own_fewer_objects(
                quantity=0, object_list=BuildingInfo.TOWN_CENTER.ID, source_player=player
            )
        _ = trigger.new_effect.change_variable(quantity=1, operation=Operation.SET, variable=player - YOU)
        clear = new_trigger(scenario, f"Crucible: clear player {player}")
        clear.enabled = False
        _ = clear.new_condition.timer(timer=CLEARED_AFTER)
        _ = clear.new_effect.kill_object(source_player=player)
        clear.looping = True
        _ = trigger.new_effect.activate_trigger(trigger_id=clear.trigger_id)
