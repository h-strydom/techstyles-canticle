"""Puts a place to bring food beside food that lies far from one (forage.py).

Without it the villagers who found bushes 28 tiles out carried every load home (#4353). Berries go to a Granary, the
meat of an animal to a Storage Pit, and both to the Town Center.
"""

from ror_missions.forage_search import seen_food
from ror_missions.our_scripts import Rules
from ror_missions.settings import rome_id

FAR = 10  # Tiles to the next place to bring it, from which on one is built.
EACH = 30  # Seconds between two looks.
CENTER = "Town Center"
# What is brought where, and how many of that building he may have in all.
STORES = (("==", "granary-first", 3), ("!=", "storage-pit-first", 7))


def store(rules: Rules) -> None:
    due = ["up-compare-goal gl-forage-look > 0", "up-compare-goal gl-time g:>= gl-forage-look"]
    rules.rule(due, ["set-goal gl-forage-near 1"])  # Nothing to build.
    rules.rule(due, [*seen_food(), "up-get-search-state gl-found"])
    first = [*due, "up-compare-goal gl-found-others > 0", "up-set-target-object search-remote c: 0"]
    rules.rule(
        first,
        [
            "up-get-point position-object gl-forage-spot-x",
            "up-get-object-data object-data-type gl-forage-kind",
            "set-goal gl-forage-near 0",
        ],
    )
    bush = rome_id("Berry Bush")
    # A villager cannot build beside every fish: who fishes walks home.
    fish = f"up-compare-goal gl-forage-kind c:!= {rome_id('Shore Fish')}"
    for how, building, most in STORES:
        kind = [f"up-compare-goal gl-forage-kind c:{how} {bush}", *([] if how == "==" else [fish])]
        rules.rule(
            [*due, "goal gl-forage-near 0", *kind],
            [
                "up-full-reset-search",
                "up-set-target-point gl-forage-spot-x",
                f"up-find-local c: {building} c: 10",
                f"up-find-local c: {rome_id(CENTER)} c: 5",
                f"up-remove-objects search-local object-data-distance c:> {FAR}",
                "up-get-search-state gl-found",
                # One that is found counts, and none makes this a 0 again, which builds.
                "up-modify-goal gl-forage-near g:= gl-found",
            ],
        )
        lacks = [*due, "goal gl-forage-near 0", *kind, f"building-type-count-total {building} < {most}"]
        rules.rule(
            [*lacks, f"up-pending-objects c: {building} < 1", f"can-build {building}"],
            ["up-set-target-point gl-forage-spot-x", f"up-build place-point 0 c: {building}"],
        )
    rules.rule(due, ["up-modify-goal gl-forage-look g:= gl-time", f"up-modify-goal gl-forage-look c:+ {EACH}"])
