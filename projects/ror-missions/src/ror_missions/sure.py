"""Gives an opponent the technologies of his army steps by triggers, so that they surely come and take nothing.

His script sends a signal at the minute of a step (army.py). One trigger hears it, and switches on those that research
for him, at no price and without keeping a building busy, so no wave is later or smaller for it. That is a gift, and
the rules say so. He gets a technology only while he owns the building where it is researched, and only in the age that
it asks for. Without one of them it waits.
"""

from collections.abc import Collection

from ror_missions.allowed import AGE_NAMES
from ror_missions.army_defaults import with_army
from ror_missions.goals import label
from ror_missions.limits import later_forms, needed, researched_at
from ror_missions.originals import AGES, Original, Player
from ror_missions.settings import RESEARCHES, all_settings
from ror_missions.signals import step_signal
from scenarios.library import Scenario, new_trigger

SETTLED = 2  # Seconds, as for all that a trigger does at the start.

type _Where = tuple[int, tuple[int, ...]]  # The building, and the ages that he must still reach.


def _groups(names: Collection[str], player: Player) -> dict[_Where, list[int]]:
    """Put the technologies together that wait for the same."""
    later = {RESEARCHES[age] for age in AGE_NAMES[AGES.index(player.age) + 1 :]}
    found: dict[_Where, list[int]] = {}
    for name in names:
        technology = RESEARCHES[name]
        ages = tuple(each for each in needed(technology) if each in later)
        found.setdefault((researched_at(technology), ages), []).append(technology)
    return found


def _give(scenario: Scenario, player: Player, where: _Where, technologies: list[int]) -> list[int]:
    """Make one trigger for each form of the building, because he has one of them. The first to fire ends the others.

    They are off until the step is heard. Returns their numbers.
    """
    building, ages = where
    forms = sorted({building, *later_forms(building)})
    name = f"{label(player)} learns {technologies}"
    triggers = [new_trigger(scenario, f"{name}, building {form}") for form in forms]
    for form, trigger in zip(forms, triggers, strict=True):
        trigger.enabled = False
        _ = trigger.new_condition.own_objects(quantity=1, object_list=form, source_player=player.number)
        for age in ages:
            _ = trigger.new_condition.research_technology(source_player=player.number, technology=age)
        for other in (each for each in triggers if each is not trigger):
            _ = trigger.new_effect.deactivate_trigger(trigger_id=other.trigger_id)
        for technology in technologies:
            _ = trigger.new_effect.research_technology(
                source_player=player.number, technology=technology, force_research_technology=1
            )
    return [trigger.trigger_id for trigger in triggers]


def _know(scenario: Scenario, player: Player, names: list[str]) -> None:
    """Give him at the start what his soldiers on the map show that he has."""
    if not (groups := _groups(names, player)):
        return
    start = new_trigger(scenario, f"{label(player)} knows {', '.join(names)}")
    _ = start.new_condition.timer(timer=SETTLED)
    for where, technologies in groups.items():
        for trigger in _give(scenario, player, where, technologies):
            _ = start.new_effect.activate_trigger(trigger_id=trigger)


def grant(scenario: Scenario, original: Original, mission: str) -> None:
    for player in original.players:
        if not (settings := all_settings().get(mission, {}).get(str(player.number))):
            continue
        _know(scenario, player, settings.get("knows", []))
        for number, step in enumerate(with_army(settings, player).get("army", []), start=1):
            if not (groups := _groups(step.get("researches", []), player)):
                continue
            heard = new_trigger(scenario, f"{label(player)} reaches step {number} of the army")
            _ = heard.new_condition.ai_signal(ai_signal=step_signal(number, player.number))
            for where, technologies in groups.items():
                for trigger in _give(scenario, player, where, technologies):
                    _ = heard.new_effect.activate_trigger(trigger_id=trigger)
