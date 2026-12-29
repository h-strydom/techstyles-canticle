"""Lets a town that wins by its food gather it evenly up to the minute that its mission allows."""

from ror_missions.our_scripts import Rules
from ror_missions.settings import SAVING_STEPS, Town

FIRST_VILLAGERS = 7  # So many come before everything else.
# Food. So far ahead of the pace of his goal his farmers cut wood, and so near to it they come back. One step of the
# line on the screen is 250.
AHEAD, AHEAD_AGAIN = 150, 50
RESOURCES = ("food", "wood", "gold", "stone")


def keep_food(rules: Rules, town: Town) -> None:
    """Let the food for a goal of the mission rise evenly, from the minute he begins to save to the one it is due.

    The line on the screen shows his food, so it says how long is left only when it keeps to that pace (try 58). Below
    the pace he saves: the soldiers of his next attack are paid first, and nothing beyond them. Ahead of it his farmers
    cut wood until it has caught up, and what lies above may go into soldiers. Who fell behind gathers as fast as his
    farmers can. Whoever has lost most villagers replaces them first.
    """
    if "keeps_food" not in town:
        return
    amount = round(town["keeps_food"][0])
    for name, goal in {"gl-keeps-pace": 286, "gl-keeps-food": 287, "gl-keeps-wood": 288, "gl-keeps-over": 289}.items():
        rules.constant(name, goal)
    rules.rule(["true"], ["set-goal gl-keeps-wood 0", "disable-self"])
    pace = ["g:= gl-time", "g:- gl-keeps-from", "c:max 0", f"c:* {amount}", "g:/ gl-keeps-span", f"c:min {amount}"]
    rules.rule(
        ["true"],
        [
            *(f"up-modify-goal gl-keeps-pace {each}" for each in pace),
            "up-get-fact food-amount 0 gl-keeps-food",
            "up-modify-goal gl-keeps-over g:= gl-keeps-food",
            "up-modify-goal gl-keeps-over g:- gl-keeps-pace",
        ],
    )
    rules.rule(
        [f"up-compare-goal gl-villagers >= {FIRST_VILLAGERS}", "up-compare-goal gl-keeps-over c:< 0"],
        ["set-goal gl-saving 1", "set-goal gl-holding 1"],
    )
    rules.rule([f"up-compare-goal gl-keeps-over c:< {AHEAD_AGAIN}"], ["set-goal gl-keeps-wood 0"])
    rules.rule([f"up-compare-goal gl-keeps-over c:>= {AHEAD}"], ["set-goal gl-keeps-wood 1"])
    # He is not done before the last minute either, however far the pace has come by then.
    nearly = amount * (SAVING_STEPS - 1) // SAVING_STEPS
    rules.rule(["up-compare-goal gl-time g:< gl-keeps-end", f"food-amount >= {nearly}"], ["set-goal gl-keeps-wood 1"])
    rules.rule(["goal gl-keeps-wood 0"], gather(town.get("gather", [100, 0, 0, 0])))
    rules.rule(["goal gl-keeps-wood 1"], gather([0, 100, 0, 0]))


def gather(shares: list[int]) -> list[str]:
    """Return the actions that give his villagers these shares of the four resources."""
    return [
        f"set-strategic-number sn-{name}-gatherer-percentage {part}"
        for name, part in zip(RESOURCES, shares, strict=True)
    ]
