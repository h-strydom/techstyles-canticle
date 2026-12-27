"""What the tests of a campaign read: the rules of a script, and the triggers of a mission."""

from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name
from ror_missions.originals import Original
from scenarios.library import Scenario, Trigger


def campaign_missions(campaign: str) -> dict[str, Original]:
    """Give the missions of a campaign by their numbers."""
    return {
        short_name(mission).removeprefix(f"{campaign}-"): load(mission)
        for mission in all_missions(KEPT)
        if short_name(mission).startswith(campaign)
    }


def rules(text: str) -> list[str]:
    return text.split("(defrule")[1:]


def ended(name: str, original: Original) -> tuple[Scenario, dict[int, int]]:
    """Lay a mission out and write how it ends. The second value gives the new number of each object."""
    scenario, ids = laid_out(original, name)
    _ = end(scenario, original, ids, name, Comfort())
    return scenario, ids


def sending(scenario: Scenario, number: int) -> list[Trigger]:
    """Give the triggers that send a number to the scripts."""
    return [
        trigger
        for trigger in scenario.trigger_manager.triggers
        if any(effect.ai_script_goal == number for effect in trigger.effects)
    ]
