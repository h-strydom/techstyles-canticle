"""Keeps the easiest level gentle where a town would begin with all the villagers that it wants there.

The stronger starts of #4287 give half of what is wanted on Moderate, and for some that is all that is wanted on Easy.
There a trigger takes some of the added ones away again, down to two thirds, and they train them as on any day.
"""

from ror_missions import changes
from ror_missions.economy import settle
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.settings import all_settings, numbers
from ror_missions.sources import ON_LEVEL, ask_level
from scenarios.library import Scenario, new_trigger


def too_many(original: Original, player: Player, mission: str) -> list[int]:
    """Give the villagers that we added for him and that he does not start with on Easy."""
    before = {thing.id for thing in original.players[player.number - 1].objects}
    villagers = [thing.id for thing in player.objects if object_name(thing.kind) == "Villager"]
    added = [each for each in villagers if each not in before]
    if not added or not (his := all_settings().get(mission, {}).get(str(player.number))):
        return []
    easy = numbers("standard", settle(player, his))["gl-villagers-wanted"]
    if len(villagers) < easy:
        return []
    return added[-(len(villagers) - easy * 2 // 3) :]


def go_easy(scenario: Scenario, original: Original, numbers_: dict[int, int], mission: str) -> None:
    """Write for everybody who would start with too many the triggers that take some away on Easy."""
    for player in changes.on_top_of(original, mission).players:
        if player.number > len(original.players) or not (spare := too_many(original, player, mission)):
            continue
        for place, asked in enumerate(ON_LEVEL["standard"]):
            trigger = new_trigger(scenario, f"{player.name} ({player.number}) starts gently on Easy {place + 1}")
            _ = trigger.new_condition.timer(timer=1)
            ask_level(trigger, asked)
            _ = trigger.new_effect.remove_object(
                source_player=player.number, selected_object_ids=[numbers_.get(each, each) for each in spare]
            )
