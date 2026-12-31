"""What the parts of foraging share (forage.py): their goals, and the search for food that he has seen."""

from ror_missions.settings import rome_id

HARD = "difficulty <= 1"
EASIER = "difficulty >= 2"
REACH = 40  # Tiles from home within which food that he has seen is near enough.
# The goals of a landing's numbers come first (two_shores.py): foraging and a landing are alternatives. The others are
# the last ones that no part names and that neither town writes, so a new one has to take the place of one of these.
GOALS = {
    **{"gl-forage-last": 179, "gl-forage-next": 256, "gl-forage-turn": 467},
    **{"gl-forage-food": 99, "gl-forage-due": 174, "gl-forage-tries": 176, "gl-forage-walking": 177},
    **{"gl-forage-walk": 178, "gl-forage-look": 287, "gl-forage-idle": 288, "gl-forage-have": 289},
    **{"gl-forage-near": 291, "gl-forage-kind": 386},
    # Points, so each takes the next number too. Never `gl-goal-x`: that is where his wave goes.
    **{"gl-forage-x": 97, "gl-forage-y": 98, "gl-forage-spot-x": 172, "gl-forage-spot-y": 173},
    "gl-home-y": 70,  # The second number of `gl-home-x` (start.per), which no script names.
}
# A villager on foot gathers nothing from these. Counted as food that he has seen, they would keep everybody at home.
DEEP_WATER = ("Salmon", "Tuna", "Whale")


def seen_food() -> list[str]:
    """Give the actions that leave the food that he has seen in the remote list, the nearest to home first."""
    return [
        "up-full-reset-search",
        "up-set-target-point gl-home-x",
        f"up-filter-distance c: -1 c: {REACH}",
        "up-filter-status c: status-resource c: list-active",
        "up-find-resource c: food c: 10",
        "up-filter-status c: status-ready c: list-active",
        "up-find-resource c: food c: 10",
        "up-remove-objects search-remote object-data-class == farm-class",
        *(f"up-remove-objects search-remote object-data-type == {rome_id(fish)}" for fish in DEEP_WATER),
        "up-clean-search search-remote object-data-distance search-order-asc",
    ]
