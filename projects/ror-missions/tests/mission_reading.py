"""What the tests of a campaign read: the rules of a script, and the triggers of a mission."""

from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name
from ror_missions.originals import Original
from ror_missions.reach import Ground, pieces
from scenarios.library import Scenario, Trigger

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}  # By the names of their settings.


def campaign_missions(campaign: str) -> dict[str, Original]:
    """Give the missions of a campaign by their numbers."""
    return {
        short_name(mission).removeprefix(f"{campaign}-"): load(mission)
        for mission in all_missions(KEPT)
        if short_name(mission).startswith(campaign)
    }


def rules(text: str) -> list[str]:
    """Give the rules of a script, without those of giving up: their last attack picks a "wave" of its own."""
    return [rule for rule in text.split("(defrule")[1:] if "gl-quit" not in rule.partition("(defconst")[0]]


def picking(text: str) -> str:
    """Return the actions that pick a wave. Several rules with the same facts hold them."""
    found = [rule.partition("=>") for rule in rules(text)]
    (facts,) = (facts for facts, _, actions in found if "up-create-group 0 0 c: wave" in actions)
    return "".join(actions for each, _, actions in found if each == facts)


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


def land_of(original: Original) -> list[int]:
    """Give the pieces of land. Walls and buildings of players do not part them, because soldiers break them."""
    ground = Ground("original", original.width, original.terrain, [(e.kind, e.x, e.y) for e in original.neutral])
    return pieces(ground, "foot")


def piece_at(original: Original, land: list[int], x: float, y: float) -> int:
    """Give the piece of the open tile nearest to a place."""
    width = original.width
    open_tiles = (place for place, piece in enumerate(land) if piece >= 0)
    return land[min(open_tiles, key=lambda place: (place % width - x) ** 2 + (place // width - y) ** 2)]
