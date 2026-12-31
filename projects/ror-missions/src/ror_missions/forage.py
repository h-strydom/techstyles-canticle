"""Sends a few villagers of a town that has no food, and may not farm, to food farther away (#4353).

Only food that its people have seen. While there is none, a villager walks round the town to look (forage_walk.py):
nobody is sent to a place because the map holds food there. It runs only where the sheet says `forages`. On Moderate
and Easy a town goes only when it starves.
"""

from ror_missions.cursor import UnreadableError
from ror_missions.forage_search import EASIER, GOALS, HARD, seen_food
from ror_missions.forage_store import store
from ror_missions.forage_walk import walk
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.our_scripts import Rules, in_numbers
from ror_missions.settings import Settings

# Foraging and a landing are alternatives: no town has both, so their parts never stand in one script and may keep
# numbers in the same goals (two_shores.py), of which none is free for each of them.
NEVER_WITH = "landing"
PATIENCE, AGAIN = 120, 60  # Seconds without any new food, and until the next try.
STARVING = 300  # The same on Moderate and Easy, where a town goes only when it starves.
FEW = 3  # So many villagers go.
AGE_PRICE, PRICE = 500, 100  # Under so much food he lacks what he wants next: the Tool Age, or a villager and a man.
STARVED = 50  # Not even a villager.
WOOD = 200  # With less, wood is what he lacks.


def _due(rules: Rules, price: int) -> None:
    """Say whether the town has stood without new food for long enough to do something about it."""
    start = ["set-goal gl-forage-turn 0", "set-goal gl-forage-walking 0", "set-goal gl-forage-tries 0"]
    start += ["set-goal gl-forage-walk 0", "set-goal gl-forage-look 0", "set-goal gl-forage-last 0"]
    start += ["set-goal gl-forage-spot-x 0", "set-goal gl-forage-spot-y 0", "set-goal gl-forage-have 0"]
    start += ["set-goal gl-forage-idle 0", "set-goal gl-forage-near 0", "set-goal gl-forage-kind 0"]
    rules.rule(["true"], [*start, "disable-self"])
    levels = ((HARD, PATIENCE), (EASIER, STARVING))
    for level, patience in levels:
        rules.rule([level], [f"set-goal gl-forage-next {patience}", "disable-self"])
    rules.rule(["true"], ["up-get-fact food-amount 0 gl-forage-food"])
    more = "up-compare-goal gl-forage-food g:> gl-forage-last"
    for level, patience in levels:
        rules.rule(
            [level, more],
            ["up-modify-goal gl-forage-next g:= gl-time", f"up-modify-goal gl-forage-next c:+ {patience}"],
        )
    rules.rule([more], ["set-goal gl-forage-walking 0", "set-goal gl-forage-tries 0"])
    rules.rule(["true"], ["up-modify-goal gl-forage-last g:= gl-forage-food", "set-goal gl-forage-due 0"])
    for level, under in ((HARD, price), (EASIER, STARVED)):
        facts = [level, "up-compare-goal gl-time g:>= gl-forage-next", f"food-amount < {under}"]
        facts += [f"wood-amount >= {WOOD}", f"unit-type-count-total villager >= {FEW}"]
        rules.rule(facts, ["set-goal gl-forage-due 1"])


def _gather(rules: Rules) -> None:
    """Send villagers to what he has seen, and have one look around when there is nothing or it brought nothing."""
    due = ["goal gl-forage-due 1"]
    search = seen_food()
    search.insert(1, f"up-find-local c: villager-class c: {FEW}")
    rules.rule(due, [*search, "up-get-search-state gl-found"])
    rules.rule([*due, "up-compare-goal gl-found-others > 0"], ["up-target-objects 0 action-default -1 -1"])
    rules.rule([*due, "up-compare-goal gl-found-others < 1"], ["set-goal gl-forage-walking 1"])
    rules.rule([*due, "up-compare-goal gl-forage-tries c:>= 1"], ["set-goal gl-forage-walking 1"])
    rules.rule(
        due,
        [
            "up-modify-goal gl-forage-look c:max 1",  # From now on: where is what was found brought?
            "up-modify-goal gl-forage-tries c:+ 1",
            "up-modify-goal gl-forage-next g:= gl-time",
            f"up-modify-goal gl-forage-next c:+ {AGAIN}",
        ],
    )


def forage(player: Player, settings: Settings, size: int) -> str:
    """Return the rules, or nothing for who is not to forage. `size` is the side of the map."""
    town = settings.get("town", {})
    if not town.get("forages"):
        return ""
    if NEVER_WITH in settings:
        raise UnreadableError("A town forages or has a landing, never both: their goals are the same numbers.")
    center = next(each for each in player.objects if object_name(each.kind) == "Town Center")
    rules = Rules()
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    _due(rules, AGE_PRICE if town.get("ages") or settings.get("on_hard", {}).get("ages") else PRICE)
    _gather(rules)
    walk(rules, (int(center.x), int(center.y)), size)
    store(rules)
    return in_numbers("\n".join(rules.lines))
