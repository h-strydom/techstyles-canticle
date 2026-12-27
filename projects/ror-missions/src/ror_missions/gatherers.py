"""Moves villagers to what is short while plenty of another resource lies unused, and back when that is over.

The shares of the sheet are fixed, and what an army costs is not: in Siege in Canaan on Hard he had under 100 food
until minute 21 while wood and gold grew to 3000 each, and his better kinds came 15 to 20 minutes late. He cannot
sell at a Market, as nobody could in the original game. One part moves at a time, once a minute at most, and the
bounds for going and coming back lie far apart, so that nobody walks to and fro. Nobody moves to a mine that is not
there, and they come back when it is used up.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings

SHORT = 100  # So little of one resource.
PLENTY = 800  # And so much of another.
FOOD_PLENTY = 1500  # Of food more: an age costs 1000, and the dearest kind on top waits for 1130 on Hard (army.py).
ENOUGH = 500  # They come back when so much of the short one is there,
LOW = 300  # or so little of the one that they left.
PART = 15  # Percent of the villagers who move. A share smaller than that is left as it is.
REACH = 40  # Tiles. Villagers move to a mine or a wood so near to where they bring it, as general/town.per asks.
FARM_WOOD = 300  # So much wood lies there before a further Farm, so that ships and transports are not kept waiting.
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


def _there(kind: str) -> list[str]:
    """Return what must hold before villagers move to a resource: that there is something to gather.

    The distance to the nearest source is -1 without one, also when the mines are empty. Food also grows on Farms.
    """
    near = f"dropsite-min-distance {kind}"
    if kind == "food":
        return [f"or ({near} > 0) (wood-amount >= {FARM_WOOD})"]
    return [f"{near} > 0", f"{near} < {REACH}"]


def _gone(kind: str) -> list[str]:
    """Return each reason for which those who moved to a resource have nothing left to gather."""
    near = f"dropsite-min-distance {kind}"
    return [] if kind == "food" else [f"or ({near} < 1) ({near} >= {REACH})"]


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
        back = [f"up-modify-sn {theirs} c:+ {PART}", f"up-modify-sn {his} c:- {PART}", f"set-goal {moved} 0", *later]
        for why in (f"or ({short}-amount > {ENOUGH}) ({source}-amount < {LOW})", *_gone(short)):
            rules.rule([f"goal {moved} 1", due, why], back)
        # Nobody passes on what was passed to him, so each can give back all that he got.
        chain = [f"gl-moved-{other}-{source}" for other in KINDS if other != source]
        chain += [f"gl-moved-{short}-{other}" for other in KINDS if other != short]
        rules.rule(
            [
                f"goal {moved} 0",
                *(f"goal {each} 0" for each in chain),
                due,
                f"{short}-amount < {SHORT}",
                f"{source}-amount > {FOOD_PLENTY if source == 'food' else PLENTY}",
                f"strategic-number {theirs} >= {PART}",
                f"strategic-number {his} >= 1",  # A resource that he never gathers he does not need.
                *_there(short),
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
            f"wood-amount >= {FARM_WOOD}",
            "up-pending-objects c: farm-first < 2",
            "can-build farm-first",
        ],
        ["build farm-first"],
    )
    return "\n".join(rules.lines).strip("\n")
