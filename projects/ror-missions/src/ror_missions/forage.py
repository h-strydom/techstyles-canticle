"""Sends a few villagers of a town that has no food, and may not farm, to food farther away (#4353).

Only food that its people have seen. While there is none, one villager walks to places around the town, farther each
time: nobody is sent to a place because the map holds food there. It runs on Hard alone, and only where the sheet says
`forages`.
"""

from itertools import product

from ror_missions.cursor import UnreadableError
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.our_scripts import Rules, in_numbers
from ror_missions.settings import Settings, rome_id

HARD = "difficulty <= 1"
# Foraging and a landing are alternatives: no town has both, so their parts never stand in one script and may keep
# numbers in the same goals (two_shores.py), of which none is free for each of them.
NEVER_WITH = "landing"
GOALS = {"gl-forage-last": 179, "gl-forage-next": 256, "gl-forage-turn": 467}
PATIENCE, AGAIN = 120, 60  # Seconds without any new food, and until the next try.
FEW = 3  # So many villagers go.
AGE_PRICE, PRICE = 500, 100  # Under so much food he lacks what he wants next: the Tool Age, or a villager and a man.
WOOD = 200  # With less, wood is what he lacks.
REACH = 40  # Tiles from home within which food that he has seen is near enough.
WALKS = (20, 30)  # Tiles from home of the places to look around, the nearer ones first.
WAYS = ((1, 0), (0, 1), (-1, 0), (0, -1))
# A villager on foot gathers nothing from these. Counted as food that he has seen, they would keep everybody at home.
DEEP_WATER = ("Salmon", "Tuna", "Whale")


def _places(home: tuple[int, int], size: int) -> list[tuple[int, int]]:
    found = [(home[0] + far * x, home[1] + far * y) for far, (x, y) in product(WALKS, WAYS)]
    return [(x, y) for x, y in found if 0 <= x < size and 0 <= y < size]


def forage(player: Player, settings: Settings, size: int) -> str:
    """Return the rules, or nothing for who is not to forage. `size` is the side of the map."""
    town = settings.get("town", {})
    if not town.get("forages"):
        return ""
    if NEVER_WITH in settings:
        raise UnreadableError("A town forages or has a landing, never both: their goals are the same numbers.")
    center = next(each for each in player.objects if object_name(each.kind) == "Town Center")
    places = _places((int(center.x), int(center.y)), size)
    rules = Rules()
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    start = ["set-goal gl-forage-last 0", f"set-goal gl-forage-next {PATIENCE}", "set-goal gl-forage-turn 0"]
    rules.rule(["true"], [*start, "disable-self"])
    # `gl-goal-x` holds the food for a moment here.
    rules.rule(["true"], ["up-get-fact food-amount 0 gl-goal-x"])
    rules.rule(
        ["up-compare-goal gl-goal-x g:> gl-forage-last"],
        ["up-modify-goal gl-forage-next g:= gl-time", f"up-modify-goal gl-forage-next c:+ {PATIENCE}"],
    )
    rules.rule(["true"], ["up-modify-goal gl-forage-last g:= gl-goal-x"])
    price = AGE_PRICE if town.get("ages") or settings.get("on_hard", {}).get("ages") else PRICE
    due = [
        HARD,
        "up-compare-goal gl-time g:>= gl-forage-next",
        f"food-amount < {price}",
        f"wood-amount >= {WOOD}",
        f"unit-type-count-total villager >= {FEW}",
    ]
    rules.rule(
        due,
        [
            "up-full-reset-search",
            f"up-find-local c: villager-class c: {FEW}",
            "up-set-target-point gl-home-x",
            f"up-filter-distance c: -1 c: {REACH}",
            "up-filter-status c: status-resource c: list-active",
            "up-find-resource c: food c: 10",
            "up-filter-status c: status-ready c: list-active",
            "up-find-resource c: food c: 10",
            "up-remove-objects search-remote object-data-class == farm-class",
            *(f"up-remove-objects search-remote object-data-type == {rome_id(fish)}" for fish in DEEP_WATER),
            "up-clean-search search-remote object-data-distance search-order-asc",
            "up-get-search-state gl-found",
        ],
    )
    seen, unseen = "up-compare-goal gl-found-others > 0", "up-compare-goal gl-found-others < 1"
    rules.rule([*due, seen], ["up-target-objects 0 action-default -1 -1"])
    for turn, (x, y) in enumerate(places):
        there = [f"set-goal gl-goal-x {x}", f"set-goal gl-goal-y {y}"]
        rules.rule([*due, unseen, f"goal gl-forage-turn {turn}"], there)
    rules.rule(
        [*due, unseen],
        [
            "up-full-reset-search",
            "up-find-local c: villager-class c: 1",
            "up-target-point gl-goal-x action-move -1 -1",
            "up-modify-goal gl-forage-turn c:+ 1",
            f"up-modify-goal gl-forage-turn c:mod {len(places)}",
        ],
    )
    rules.rule(due, ["up-modify-goal gl-forage-next g:= gl-time", f"up-modify-goal gl-forage-next c:+ {AGAIN}"])
    return in_numbers("\n".join(["(defconst gl-goal-y 66)", *rules.lines]))
