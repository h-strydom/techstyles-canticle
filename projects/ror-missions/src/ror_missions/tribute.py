"""Writes the tribute of an ally: he asks for gold again and again, and the first miss makes him your enemy.

The file of the original knows nothing of it, so triggers ask, count the time, and begin the war. The game counts all
that you ever sent to a player, so each time the sum must have grown by one more payment.
"""

from ror_missions.changes import ALLY, tribute
from ror_missions.goals import ENEMY, label, you
from ror_missions.originals import Original
from ror_missions.signals import WAR, signal
from scenarios.library import Scenario, Trigger, new_trigger

# A player's stock with this number plus that of another holds what he has sent to him, in every resource. The game has
# no such count for gold alone, and whether a trigger reads it here must be seen in the game.
SENT_TO = 450
ASKS = 40  # Two hours of asking, at every 3 minutes.
SETTLED = 2  # Seconds. So late the stances of the start are set for sure.


def _war(trigger: Trigger, one: int, other: int) -> None:
    for source, target in ((one, other), (other, one)):
        _ = trigger.new_effect.change_diplomacy(diplomacy=ENEMY, source_player=source, target_player=target)


def ask(scenario: Scenario, original: Original, mission: str) -> None:
    """Write the triggers of the tribute of a mission, when it has one."""
    terms = tribute(mission)
    if not terms:
        return
    person, number = you(original).number, terms["player"]
    who = label(original.players[number - 1])
    name = original.players[number - 1].name
    waiting: list[Trigger] = []
    for time in range(1, ASKS + 1):
        demand = new_trigger(scenario, f"{who} asks for tribute, time {time}")
        _ = demand.new_condition.timer(timer=time * terms["every"])
        _ = demand.new_effect.display_instructions(
            source_player=person,
            display_time=terms["within"],
            message=f"The {name} demand {terms['gold']} gold. You have {terms['within']} seconds to send it.",
        )
        missed = new_trigger(scenario, f"tribute {time} did not reach {who}")
        _ = missed.new_condition.timer(timer=time * terms["every"] + terms["within"])
        _ = missed.new_condition.accumulate_attribute(
            quantity=time * terms["gold"], attribute=SENT_TO + number, source_player=person, inverted=1
        )
        _war(missed, person, number)
        waiting += [demand, missed]
    war = new_trigger(scenario, f"you are no ally of {who} any more")
    _ = war.new_condition.timer(timer=SETTLED)
    _ = war.new_condition.diplomacy_state(quantity=ALLY, inverted=1, source_player=person, target_player=number)
    _war(war, person, number)
    for friend in terms["friends"]:
        _war(war, friend, number)
    _ = war.new_effect.ai_script_goal(ai_script_goal=signal(WAR, number))  # His script waits for it.
    _ = war.new_effect.display_instructions(
        source_player=person, display_time=20, message=f"The {name} are at war with you."
    )
    for each in waiting:
        _ = war.new_effect.deactivate_trigger(trigger_id=each.trigger_id)
