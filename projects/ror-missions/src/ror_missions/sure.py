"""Gives an opponent the technologies of his army steps by triggers, so that they surely come and take nothing.

His script sends a signal at the minute of a step (army.py). A trigger then researches for him, at no price and without
keeping a building busy, so no wave is later or smaller for it. That is a gift, and the rules say so. He gets a
technology only while he owns the building where it is researched, and otherwise when he has one again.
"""

from collections.abc import Collection

from ror_missions.goals import label
from ror_missions.limits import later_forms, researched_at
from ror_missions.opponents import RESEARCHES
from ror_missions.originals import Original, Player
from ror_missions.settings import all_settings
from ror_missions.signals import step_signal
from scenarios.library import Scenario, new_trigger


def _by_building(names: Collection[str]) -> dict[int, list[int]]:
    found: dict[int, list[int]] = {}
    for name in names:
        found.setdefault(researched_at(RESEARCHES[name]), []).append(RESEARCHES[name])
    return found


def _give(scenario: Scenario, player: Player, signal: int, building: int, technologies: list[int]) -> None:
    """Make one trigger for each form of the building, because he has one of them. The first to fire ends the others."""
    forms = sorted({building, *later_forms(building)})
    name = label(player)
    triggers = [new_trigger(scenario, f"{name} learns, signal {signal}, building {form}") for form in forms]
    for form, trigger in zip(forms, triggers, strict=True):
        _ = trigger.new_condition.ai_signal(ai_signal=signal)
        _ = trigger.new_condition.own_objects(quantity=1, object_list=form, source_player=player.number)
        for other in (each for each in triggers if each is not trigger):
            _ = trigger.new_effect.deactivate_trigger(trigger_id=other.trigger_id)
        for technology in technologies:
            _ = trigger.new_effect.research_technology(
                source_player=player.number, technology=technology, force_research_technology=1
            )


def grant(scenario: Scenario, original: Original, mission: str) -> None:
    for player in original.players:
        steps = all_settings().get(mission, {}).get(str(player.number), {}).get("army", [])
        for number, step in enumerate(steps, start=1):
            for building, technologies in _by_building(step.get("researches", [])).items():
                signal = step_signal(number, player.number)
                _give(scenario, player, signal, building, technologies)
