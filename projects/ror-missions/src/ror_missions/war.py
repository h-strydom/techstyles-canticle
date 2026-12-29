"""Writes the triggers that begin a war with an opponent who waits for it.

You begin it by ending the alliance with him.
"""

from ror_missions.changes import ALLY, wakes
from ror_missions.goals import ENEMY, label, you
from ror_missions.originals import Original, Player
from ror_missions.settings import all_settings
from scenarios.library import Scenario, Trigger, new_trigger

SETTLED = 2  # Seconds. So late the stances of the start are set for sure.


def _war(trigger: Trigger, person: int, number: int) -> None:
    for one, other in ((number, person), (person, number)):
        _ = trigger.new_effect.change_diplomacy(diplomacy=ENEMY, source_player=one, target_player=other)


def war_when_left(scenario: Scenario, person: int, number: int, who: str) -> Trigger:
    """Begin a war as soon as the person has a player no longer as an ally: Neutral or Enemy, either one."""
    left = new_trigger(scenario, f"you are no ally of {who} any more")
    _ = left.new_condition.timer(timer=SETTLED)
    _ = left.new_condition.diplomacy_state(quantity=ALLY, inverted=1, source_player=person, target_player=number)
    _war(left, person, number)
    return left


def _begins_himself(scenario: Scenario, person: int, him: Player, mission: str) -> None:
    if all_settings().get(mission, {}).get(str(him.number), {}).get("attack", {}).get("turns"):
        begins = new_trigger(scenario, f"{label(him)} goes to war with you")
        _ = begins.new_condition.ai_signal(ai_signal=him.number)  # His script sends it.
        _war(begins, person, him.number)


def wake(scenario: Scenario, original: Original, mission: str) -> None:
    """Let a player who waits go to war when the person begins it, or when he begins it himself."""
    person = you(original).number
    by_number = {player.number: player for player in original.players}
    for number in wakes(mission):
        _ = war_when_left(scenario, person, number, label(by_number[number]))
        _begins_himself(scenario, person, by_number[number], mission)
