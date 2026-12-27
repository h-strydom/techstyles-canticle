"""Keeps a guard around the town of an opponent who only defends it, and replaces nobody who stands elsewhere.

The numbers of an army count all that he has of a kind, so a lost post would come back as soldiers at his town. This
counts only those near his town, and the number is the same on every level.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings, rome_id

NEAR = 15  # Tiles around his town.


def home_guard(settings: Settings, ready: list[str]) -> str:
    """Return the part of a script. `ready` holds what stands before every soldier."""
    rules = Rules()
    for name, count in settings.get("guard", {}).items():
        kind = rome_id(name)
        rules.rule(
            ["true"],
            [
                "up-full-reset-search",
                "up-set-target-point gl-home-x",
                f"up-filter-distance c: -1 c: {NEAR}",
                f"up-find-local c: {kind} c: 40",
                "up-get-search-state gl-found",
            ],
        )
        due = [f"up-compare-goal gl-found < {count}", f"up-pending-objects c: {kind} < 1"]
        rules.rule([*ready, *due, f"can-train {kind}"], [f"train {kind}"])
    return "\n".join(rules.lines)
