"""Writes the triggers that begin a war with an opponent who waits for it.

Where you are allies, you begin it by ending the alliance. Where only he calls you an ally, so that your Priest can
convert him, it begins when you take or destroy something of his, or set him to enemy.
"""

from ror_missions.changes import ALLY, harmed, on_top_of, wakes
from ror_missions.conversion import left_out
from ror_missions.goals import ENEMY, label, you
from ror_missions.originals import Original, Player
from ror_missions.settings import all_settings
from scenarios.library import Scenario, Trigger, new_trigger

SETTLED = 2  # Seconds. So late the stances of the start are set for sure.
# The classes of villagers, infantry and archers. A Priest has another, so yours is none of these.
TRAINED = (4, 6, 0)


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


def _by_hand(scenario: Scenario, person: int, number: int, who: str) -> None:
    chosen = new_trigger(scenario, f"you have made {who} your enemy")
    _ = chosen.new_condition.timer(timer=SETTLED)
    _ = chosen.new_condition.diplomacy_state(quantity=ENEMY, source_player=person, target_player=number)
    _war(chosen, person, number)


def _taken(scenario: Scenario, original: Original, numbers: dict[int, int], mission: str, him: Player) -> list[Trigger]:
    """Begin the war when you convert or destroy something that he has at the start.

    One trigger for each thing and each way, because a condition on a dead one spoils its whole trigger (F-0051).
    What we added may be taken away again on Easy (gentle.py), which must begin no war. So only his own count there.
    Give the triggers that see a convert.
    """
    converts: list[Trigger] = []
    person, number = you(original).number, him.number
    own = {thing.id for thing in him.objects}
    for thing in on_top_of(original, mission).players[number - 1].objects:
        if thing.id not in numbers or left_out(thing.kind):
            continue
        taken = new_trigger(scenario, f"you have taken {thing.id} of {label(him)}")
        _ = taken.new_condition.capture_object(unit_object=numbers[thing.id], source_player=person)
        _war(taken, person, number)
        converts.append(taken)
        if thing.id in own:
            broken = new_trigger(scenario, f"{thing.id} of {label(him)} is destroyed")
            _ = broken.new_condition.destroy_object(unit_object=numbers[thing.id])
            _war(broken, person, number)
    return converts


def _first_man(scenario: Scenario, original: Original, halves: dict[int, tuple[int, int]]) -> list[Trigger]:
    """See your first man, whom you can only have converted, and begin the war with the town on whose half he is.

    A town trains new ones, which no trigger names. Only the first counts, so that a villager of yours who walks over
    to the other town later begins nothing there.
    """
    person = you(original).number
    firsts: list[Trigger] = []
    for number, (west, east) in halves.items():
        for group in TRAINED:
            first = new_trigger(scenario, f"your first man is from player {number} (class {group})")
            _ = first.new_condition.objects_in_area(
                quantity=1,
                object_group=group,
                source_player=person,
                area_x1=west,
                area_y1=0,
                area_x2=east,
                area_y2=original.height - 1,
            )
            _war(first, person, number)
            firsts.append(first)
    for first in firsts:
        _switch_off(first, firsts)
    return firsts


def _switch_off(trigger: Trigger, others: list[Trigger]) -> None:
    for other in others:
        _ = trigger.new_effect.deactivate_trigger(trigger_id=other.trigger_id)


def _begins_himself(scenario: Scenario, person: int, him: Player, mission: str) -> None:
    if all_settings().get(mission, {}).get(str(him.number), {}).get("attack", {}).get("turns"):
        begins = new_trigger(scenario, f"{label(him)} goes to war with you")
        _ = begins.new_condition.ai_signal(ai_signal=him.number)  # His script sends it.
        _war(begins, person, him.number)


def wake(scenario: Scenario, original: Original, numbers: dict[int, int], mission: str) -> None:
    """Let a player who waits go to war when the person begins it, or when he begins it himself."""
    person = you(original).number
    by_number = {player.number: player for player in original.players}
    for number in wakes(mission):
        _ = war_when_left(scenario, person, number, label(by_number[number]))
        _begins_himself(scenario, person, by_number[number], mission)
    halves = harmed(mission)
    converts: list[Trigger] = []
    for number in halves:
        _by_hand(scenario, person, number, label(by_number[number]))
        converts += _taken(scenario, original, numbers, mission, by_number[number])
        _begins_himself(scenario, person, by_number[number], mission)
    if halves:
        # Who was here from the start says by himself whose he is. These triggers stand first, so they are first.
        firsts = _first_man(scenario, original, halves)
        for convert in converts:
            _switch_off(convert, firsts)
