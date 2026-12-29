"""Lets a town that wins by its food gather it evenly up to the minute that its mission allows."""

from ror_missions.our_scripts import Rules
from ror_missions.settings import SAVING_STEPS, Town, rome_id

FIRST_VILLAGERS = 7  # So many come before everything else.
# Food. So far off the pace of his goal one farmer goes to the wood or comes back, at most once a minute.
OFF = 50
EACH = 60  # Seconds.
# Wood that lies unused: so much, and he builds Houses and Barracks, up to so many. He has no other use for it.
RICH = 2500
SINKS = {"House": 14, "Barracks": 3}
RESOURCES = ("food", "wood", "gold", "stone")
_FOOD, _WOOD = (f"sn-{name}-gatherer-percentage" for name in RESOURCES[:2])


def keep_food(rules: Rules, town: Town) -> None:
    """Let the food for a goal of the mission rise evenly, from the minute he begins to save to the one it is due.

    The line on the screen shows his food, so it says how long is left only when it keeps to that pace (try 58). His
    farmers stay: one at a time goes to the wood or comes back, and never more than half of them are away (#4333).
    Below the pace he saves: the soldiers of his next attack are paid first, and nothing beyond them. Ahead of it, and
    in any case one step short of his goal before the last minute, he spends on the soldiers and villagers he lacks.
    """
    if "keeps_food" not in town:
        return
    amount = round(town["keeps_food"][0])
    for name, goal in {"gl-keeps-pace": 286, "gl-keeps-food": 287, "gl-keeps-next": 288, "gl-keeps-over": 289}.items():
        rules.constant(name, goal)
    shares = town.get("gather", [100, 0, 0, 0])
    most, fewest = shares[0], (shares[0] + 1) // 2
    rules.rule(["true"], [*gather(shares), "set-goal gl-keeps-next 0", "disable-self"])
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
    nearly = amount * (SAVING_STEPS - 1) // SAVING_STEPS
    early = f"or (up-compare-goal gl-time g:>= gl-keeps-end) (food-amount < {nearly})"
    rules.rule(
        [f"up-compare-goal gl-villagers >= {FIRST_VILLAGERS}", "up-compare-goal gl-keeps-over c:< 0", early],
        ["set-goal gl-saving 1", "set-goal gl-holding 1"],
    )
    later = ["up-modify-goal gl-keeps-next g:= gl-time", f"up-modify-goal gl-keeps-next c:+ {EACH}"]
    due = ["up-compare-goal gl-time g:>= gl-keeps-from", "up-compare-goal gl-time g:>= gl-keeps-next"]
    for off, bound, mine, theirs in (
        (f"c:< -{OFF}", f"< {most}", "+", "-"),
        (f"c:> {OFF}", f"> {fewest}", "-", "+"),
    ):
        rules.rule(
            [*due, f"up-compare-goal gl-keeps-over {off}", f"strategic-number {_FOOD} {bound}"],
            [f"up-modify-sn {_FOOD} g:{mine} gl-keeps-step", f"up-modify-sn {_WOOD} g:{theirs} gl-keeps-step", *later],
        )
    # A last step goes no farther than all of them, or half.
    for bound, share in ((f"> {most}", most), (f"< {fewest}", fewest)):
        rules.rule([f"strategic-number {_FOOD} {bound}"], gather([share, 100 - share, 0, 0]))
    for name, number in SINKS.items():
        kind = rome_id(name)
        full = f"building-type-count-total {kind} < {number}"
        rules.rule([f"wood-amount > {RICH}", full, f"can-build {kind}"], [f"build {kind}"])


def gather(shares: list[int]) -> list[str]:
    """Return the actions that give his villagers these shares of the four resources."""
    return [
        f"set-strategic-number sn-{name}-gatherer-percentage {part}"
        for name, part in zip(RESOURCES, shares, strict=True)
    ]
