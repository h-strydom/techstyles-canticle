"""Moves villagers to what is short while plenty of another resource lies unused, and back when that is over.

The shares of the sheet are fixed, and what an army costs is not: in Siege in Canaan on Hard he had under 100 food
until minute 21 while wood and gold grew to 3000 each, and his better kinds came 15 to 20 minutes late. He cannot
sell at a Market, as nobody could in the original game. One part moves at a time, once a minute at most, and the
bounds for going and coming back lie far apart, so that nobody walks to and fro.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings

SHORT = 100  # So little of one resource.
PLENTY = 800  # And so much of another.
ENOUGH = 500  # They come back when so much of the short one is there,
LOW = 300  # or so little of the one that they left.
PART = 15  # Percent of the villagers who move.
STAYS = 10  # Percent who stay with a resource, whatever else is short.
EVERY = 60  # Seconds.
KINDS = ("food", "wood", "gold")  # Stone is for his Wonder alone.
GOALS = 400  # One goal for each pair from here on, then the time of the next move and the farms.
PAIRS = tuple((source, short) for source in KINDS for short in KINDS if source != short)


def balances(settings: Settings) -> bool:
    """Say whether his villagers move. A goal of food and a Wonder have shares of their own."""
    town = settings.get("town")
    return town is not None and not any(each in town for each in ("keeps_food", "wonder", "monument"))


def forgotten() -> list[str]:
    """Return the actions for when new shares of the sheet replace what was moved."""
    return [f"set-goal gl-moved-{source}-{short} 0" for source, short in PAIRS]


def balance(waits: list[str]) -> str:
    """Return the rules. `waits` is what a farm waits for."""
    rules = Rules()
    for number, (source, short) in enumerate(PAIRS):
        rules.constant(f"gl-moved-{source}-{short}", GOALS + number)
    rules.constant("gl-balance-at", GOALS + len(PAIRS))
    rules.constant("gl-farms-short", GOALS + len(PAIRS) + 1)
    rules.rule(["true"], [*forgotten(), "set-goal gl-balance-at 0", "disable-self"])
    due = "up-compare-goal gl-time g:>= gl-balance-at"
    later = ["up-modify-goal gl-balance-at g:= gl-time", f"up-modify-goal gl-balance-at c:+ {EVERY}"]
    for source, short in PAIRS:
        moved = f"gl-moved-{source}-{short}"
        theirs, his = (f"sn-{each}-gatherer-percentage" for each in (source, short))
        rules.rule(
            [
                f"goal {moved} 1",
                due,
                f"or ({short}-amount > {ENOUGH}) ({source}-amount < {LOW})",
            ],
            [f"up-modify-sn {theirs} c:+ {PART}", f"up-modify-sn {his} c:- {PART}", f"set-goal {moved} 0", *later],
        )
        rules.rule(
            [
                f"goal {moved} 0",
                due,
                f"{short}-amount < {SHORT}",
                f"{source}-amount > {PLENTY}",
                f"strategic-number {theirs} >= {PART + STAYS}",
                f"strategic-number {his} >= 1",  # A resource that he never gathers he does not need.
            ],
            [f"up-modify-sn {theirs} c:- {PART}", f"up-modify-sn {his} c:+ {PART}", f"set-goal {moved} 1", *later],
        )
    rules.rule(
        ["true"],
        [
            "up-modify-goal gl-farms-short g:= gl-villagers-wanted",
            "up-modify-goal gl-farms-short c:* 2",
            "up-modify-goal gl-farms-short c:/ 3",
        ],
    )
    rules.rule(
        [
            *waits,
            "or (goal gl-moved-wood-food 1) (goal gl-moved-gold-food 1)",
            "up-compare-goal gl-farms g:< gl-farms-short",
            "up-pending-objects c: farm-first < 2",
            "can-build farm-first",
        ],
        ["build farm-first"],
    )
    return "\n".join(rules.lines).strip("\n")
