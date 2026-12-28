"""Ends the waves by land of an opponent while the person has no building on the side of the water where he starts.

A wave whose goal no land leads to stands at the shore, and the next one takes the same men there again. In Yamato 6
four Composite Bowmen and two Stone Throwers stood there from minute 6 to 30, and the ship could take none of them.
Whether land leads somewhere a script cannot be trusted to say, because a wall closes a way as water does. So the
sheet says where the person moves to (`moved` under `landing`), and triggers say whether a building of his is still on
his first side. While none is, the waves by land stop and the one that is out goes home. A town on each side leaves
them on, and they go on again when he builds there again.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings
from ror_missions.signals import CUT_OFF, JOINED, signal

GOAL = 412


def cut_off_by_water(rules: Rules, number: int, settings: Settings) -> list[str]:
    """Write the rules that end his waves by land, and give what stands before every wave."""
    if "moved" not in settings.get("landing", {}) or settings.get("attack", {}).get("how"):
        return []
    rules.constant("gl-cut-off", GOAL)
    rules.rule(["true"], ["set-goal gl-cut-off 0", "disable-self"])
    cut, joined = (f"trigger {signal(kind, number)}" for kind in (CUT_OFF, JOINED))
    rules.rule(
        [f"event-detected {cut}", "goal gl-cut-off 0"],
        [
            "set-goal gl-cut-off 1",
            "up-full-reset-search",
            "up-set-group search-local c: wave",
            "up-target-point gl-home-x action-move -1 -1",
            "up-modify-group-flag 0 c: wave",
            "up-reset-group c: wave",
        ],
    )
    rules.rule([f"event-detected {cut}"], [f"acknowledge-event {cut}"])
    rules.rule([f"event-detected {joined}"], ["set-goal gl-cut-off 0", f"acknowledge-event {joined}"])
    return ["goal gl-cut-off 0"]
