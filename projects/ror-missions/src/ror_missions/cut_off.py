"""Ends the waves by land of an opponent once the person has moved over the water.

A wave whose goal no land leads to stands at the shore, and the next one takes the same men there again. In Yamato 6
four Composite Bowmen and two Stone Throwers stood there from minute 6 to 30, and the ship could take none of them.
Whether land leads somewhere a script cannot be trusted to say, because a wall closes a way as water does. So the
sheet says it: whoever lands where the person has moved to (`moved` under `landing`) comes by ship only from then on.
The wave that is out goes home.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings
from ror_missions.signals import MOVED, signal

GOAL = 412


def cut_off_by_water(rules: Rules, number: int, settings: Settings) -> list[str]:
    """Write the rules that end his waves by land, and give what stands before every wave."""
    if "moved" not in settings.get("landing", {}) or settings.get("attack", {}).get("how"):
        return []
    rules.constant("gl-cut-off", GOAL)
    rules.rule(["true"], ["set-goal gl-cut-off 0", "disable-self"])
    rules.rule(
        [f"event-detected trigger {signal(MOVED, number)}"],
        [
            "set-goal gl-cut-off 1",
            "up-full-reset-search",
            "up-set-group search-local c: wave",
            "up-target-point gl-home-x action-move -1 -1",
            "up-modify-group-flag 0 c: wave",
            "up-reset-group c: wave",
            "disable-self",
        ],
    )
    return ["goal gl-cut-off 0"]
