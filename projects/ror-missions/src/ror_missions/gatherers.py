"""Moves villagers to what is short while plenty of another resource lies unused, and back when that is over.

The shares of the sheet are fixed, and what an army costs is not: in Siege in Canaan on Hard he had under 100 food
until minute 21 while wood and gold grew to 3000 each. He cannot sell at a Market, as nobody could in the original
game. Every move has one form and one table of bounds. One part moves at a time, once a minute at most, and nobody
passes on what was passed to him.

Wood comes first when wood and food are short, because wood makes the Farms. Villagers go to a mine or a wood only
within the walk that general/town.per allows, and to the food only with wood for a Farm: the game counts Farms as
food when it says how far food lies, so it cannot tell whether there is other food.

Only a town that attacks has this. One that never does, or that its sheet calls weak, keeps its shares.
"""

from collections.abc import Iterable
from typing import NamedTuple

from ror_missions.our_scripts import Rules
from ror_missions.settings import RESEARCHES, Settings, presses


class Bounds(NamedTuple):
    short: int  # Villagers move to it below this,
    enough: int  # and come back from that move above this.
    plenty: int  # They leave it above this,
    low: int  # and come back to it below this.


BOUNDS = {
    # A town saves 1000 food for its age, and up to 1130 for a kind on top (army.py): that is not plenty.
    "food": Bounds(short=100, enough=1200, plenty=1500, low=300),
    "wood": Bounds(short=100, enough=500, plenty=800, low=300),
    "gold": Bounds(short=100, enough=500, plenty=800, low=300),
}
# On Hard, whatever lies unused for long becomes what is short (#4286): so much of one while so little of another.
HARD, GLUT, LEAN = "difficulty <= 1", 1000, 500
COMFORT = 800  # So much of wood or gold is there before they go back: below `LEAN` they came, and 500 gave no gap.
UNUSED = (
    *(("wood", "food"), ("food", "wood"), ("gold", "food"), ("gold", "wood")),
    *(("food", "gold"), ("wood", "gold")),  # To a mine, while one is left within the walk.
)
# What is all but gone is made up for from a smaller heap (Naval Warfare: no wood for twenty minutes).
GONE, SOME = 150, 500
# Above what sends them back, or they return at once: gold has that line higher where a wave costs much of it.
GAP = 400
# No further Farm on Hard while food piles up, nor more Farms than villagers whom the shares send to food.
NO_FARM = (
    f"or (food-amount < {GLUT}) (difficulty >= 2)",
    "or (up-compare-goal gl-farms g:< gl-farmers) (difficulty >= 2)",
)
FARMERS = 434
SAVES_FOR = 120  # Seconds in a stretch for which villagers wait for a research, and as long again not.
SHORTEST_FIRST = ("wood", "food", "gold")  # Stone is for a Wonder alone.
PART = 15  # Percent of the villagers who move. A share smaller than that is left as it is.
FARM_NOW = 100  # For whoever presses: more never lay there, and his food gatherers stood without a Farm.
GOLD_AT_LEAST = 500  # Above this gold is plenty, at the lowest, for whoever presses.
AGE_GOAL = 284  # 1 while the gold is for an age.
IRON, COMPLETE = 103, 3  # The technology of the Iron Age, and the status of one that is done.
AGE_FOOD = {"Tool Age": 500, "Bronze Age": 800, "Iron Age": 1000}  # What each costs, as in the game that we port.
AGE_GOLD = 800  # What the Iron Age costs in gold, as in the game that we port. Its tree names no price.
AGE_FOOD_GOAL = 354  # 1 while the food is for an age.
BACK_GOAL, BACK_LATER = 355, 90  # The goal, and the seconds beyond those of the next move.
STARVED_GOAL = 356  # 1 while cutters of a weak town gather food.
FOR_ONE, ENOUGH, TO_SPARE, SPENT = 50, 200, 300, 100  # Food for a villager and beyond him; wood to spare and gone.
KEPT_AT_WOOD = 10  # Percent who stay at the wood.
PAID_FOR = 2  # The status of a research that is paid: it is under way or done.
REACH = 30  # Tiles. The walk with a load that general/town.per allows.
FARM_WOOD = 300  # So much wood lies there for a further Farm, so that ships and transports are not kept waiting.
EVERY = 60  # Seconds.
GOALS = 400  # One goal for each pair from here on, then the time of the next move and the farms.
PAIRS = tuple((source, short) for short in SHORTEST_FIRST for source in SHORTEST_FIRST if source != short)


def balances(settings: Settings) -> bool:
    """Say whether his villagers move.

    A goal of food and a Wonder have shares of their own.
    """
    town = settings.get("town")
    if town is None or any(each in town for each in ("keeps_food", "wonder", "monument", "weak")):
        return False
    return any(each in settings for each in ("attack", "landing", "fleet"))


def forgotten() -> list[str]:
    """Return the actions for when new shares of the sheet replace what was moved."""
    return [f"set-goal gl-moved-{source}-{short} 0" for source, short in PAIRS]


def _there(kind: str, farm: int) -> list[str]:
    """Return what must hold before villagers move to a resource: a place where they can work."""
    if kind == "food":
        return [f"wood-amount >= {farm}"]
    return [f"dropsite-min-distance {kind} > 0", f"dropsite-min-distance {kind} <= {REACH}"]  # -1: there is none.


def _gone(kind: str, farm: int) -> list[str]:
    """Return what holds when those who moved to a resource have no place to work any more."""
    none = f"or (dropsite-min-distance {kind} < 1) (dropsite-min-distance {kind} > {REACH})"
    return [none, f"wood-amount < {farm}"] if kind == "food" else [none]


def _keeps_food(rules: Rules, ages: Iterable[str]) -> bool:
    """Add the rules that say on Hard whether his food is for an age that he has still to pay, if he asks for one."""
    asked = [(RESEARCHES[age], AGE_FOOD[age]) for age in ages]
    if not asked:
        return False
    rules.constant("gl-age-food", AGE_FOOD_GOAL)
    rules.rule(["true"], ["set-goal gl-age-food 0"])
    for age, price in asked:
        rules.rule(
            [HARD, f"up-research-status c: {age} < {PAID_FOR}", f"food-amount < {price}"], ["set-goal gl-age-food 1"]
        )
    return True


def _not_back_at_once(rules: Rules) -> str:
    """Add the rules of the time from which a move may be taken back, and return the fact that asks for it.

    On Hard that is two and a half minutes after the last move: taken back after one, they walked to and fro (#4326).
    """
    rules.constant("gl-back-at", BACK_GOAL)
    rules.rule(["true"], ["up-modify-goal gl-back-at g:= gl-balance-at"])
    rules.rule([HARD], [f"up-modify-goal gl-back-at c:+ {BACK_LATER}"])
    return "up-compare-goal gl-time g:>= gl-back-at"


def balance(waits: list[str], gold: int = 0, share: int = 0, ages: Iterable[str] = (), *, unused: bool = False) -> str:
    """Return the rules. `waits` is what a farm waits for.

    With `gold`, the gold of one of his largest waves, gold is plenty above that already: it lay unused while food and
    wood held his attacks back (Acropolis, minute 9: 771 of gold, 61 of food). Then half of his `share` of gold goes to
    each of the two, and a Farm waits for less wood, because it never had more (Canaan: under 60 up to minute 14).
    While he saves for the Iron Age among `ages`, gold is plenty only beyond its price and a wave.
    With `unused`, on Hard what lies unused for long moves too (#4286). The food of an age among `ages` that he has
    still to pay is not unused then (#4326).
    """
    farm = FARM_NOW if gold else FARM_WOOD
    bounds = dict(BOUNDS)
    if gold:
        plenty = max(GOLD_AT_LEAST, gold)
        bounds["gold"] = bounds["gold"]._replace(plenty=plenty, low=plenty // 2)
    rules = Rules()
    for number, (source, short) in enumerate(PAIRS):
        rules.constant(f"gl-moved-{source}-{short}", GOALS + number)
    rules.constant("gl-balance-at", GOALS + len(PAIRS))
    rules.constant("gl-farms-short", GOALS + len(PAIRS) + 1)
    rules.rule(["true"], [*forgotten(), "set-goal gl-balance-at 0", "disable-self"])
    age = AGE_GOLD if "Iron Age" in ages else 0
    saves = bool(gold and age)
    if saves:
        rules.constant("gl-age-gold", AGE_GOAL)
        rules.rule(["true"], ["set-goal gl-age-gold 0"])
        price = age + gold
        rules.rule([f"up-research-status c: {IRON} < {COMPLETE}", f"gold-amount < {price}"], ["set-goal gl-age-gold 1"])
    keeps = unused and _keeps_food(rules, ages)
    # A resource of which he still pays an age with stays: the goal that says so, for each.
    held = {kind: goal for kind, goal, on in (("gold", "gl-age-gold", saves), ("food", "gl-age-food", keeps)) if on}
    due = "up-compare-goal gl-time g:>= gl-balance-at"
    later = ["up-modify-goal gl-balance-at g:= gl-time", f"up-modify-goal gl-balance-at c:+ {EVERY}"]
    waited = [due, _not_back_at_once(rules)] if unused else [due]
    for source, short in PAIRS:
        moved = f"gl-moved-{source}-{short}"
        part = share // 2 if gold and share and source == "gold" else PART
        theirs, his = (f"sn-{each}-gatherer-percentage" for each in (source, short))
        back = [f"up-modify-sn {theirs} c:+ {part}", f"up-modify-sn {his} c:- {part}", f"set-goal {moved} 0", *later]
        low = f"({source}-amount < {bounds[source].low})"
        enough: list[tuple[list[str], int]] = [([], bounds[short].enough)]
        if unused and (source, short) in UNUSED and short != "food":  # Food has its gap already.
            enough = [([HARD], COMFORT), (["difficulty >= 2"], bounds[short].enough)]
        for level, much in enough:
            rules.rule([*level, f"goal {moved} 1", *waited, f"or ({short}-amount > {much}) {low}"], back)
        rules.rule([f"goal {moved} 1", due, *_gone(short, farm)], back)
        paying = [held[source]] if source in held else []
        for goal in paying:
            rules.rule([f"goal {moved} 1", due, f"goal {goal} 1"], back)
        # So each can give back all that he got, and no share goes below nothing.
        chain = [f"gl-moved-{other}-{source}" for other in bounds if other != source]
        chain += [f"gl-moved-{short}-{other}" for other in bounds if other != short]
        free = [
            f"goal {moved} 0",
            *(f"goal {each} 0" for each in chain),
            *(f"goal {goal} 0" for goal in paying),
            due,
        ]
        able = [
            f"strategic-number {theirs} >= {part}",
            f"strategic-number {his} >= 1",  # A resource that he never gathers he does not need.
            *_there(short, farm),
        ]
        move = [f"up-modify-sn {theirs} c:- {part}", f"up-modify-sn {his} c:+ {part}", f"set-goal {moved} 1", *later]
        lacks = [f"{short}-amount < {bounds[short].short}", f"{source}-amount > {bounds[source].plenty}"]
        rules.rule([*free, *lacks, *able], move)
        if unused and (source, short) in UNUSED:
            for little, much in ((LEAN, GLUT), (GONE, SOME)):
                over = max(much, bounds[source].low + GAP)
                rules.rule([HARD, *free, f"{short}-amount < {little}", f"{source}-amount > {over}", *able], move)
    rules.rule(
        ["true"],
        [
            "up-modify-goal gl-farms-short g:= gl-villagers-wanted",
            "up-modify-goal gl-farms-short c:* 2",
            "up-modify-goal gl-farms-short c:/ 3",
        ],
    )
    # On Hard a House comes before the room runs out, while wood lies there for it.
    house = ["housing-headroom < 10", "population-headroom > 0", "up-pending-objects c: house-first < 2"]
    rules.rule([HARD, f"wood-amount >= {GLUT}", *house, "can-build house-first"], ["build house-first"])
    rules.rule(
        [
            *waits,
            "or (goal gl-moved-wood-food 1) (goal gl-moved-gold-food 1)",
            "up-compare-goal gl-farms g:< gl-farms-short",
            f"wood-amount >= {farm}",
            "up-pending-objects c: farm-first < 2",
            "can-build farm-first",
        ],
        ["build farm-first"],
    )
    return "\n".join(rules.lines).strip("\n")


FED = 273  # A goal: so many Farms his gatherers of food need.
WILD = 40  # So far from home berries and animals still feed them, in tiles,
MOST_WILD = 40  # and so many of them are counted.


def farmers(rules: Rules, settings: Settings) -> None:
    """Count the villagers whom the shares send to food. It stands in front of the rule that builds a Farm."""
    at_once = settings.get("town", {}).get("farms_at_once", False)
    if not (at_once or (balances(settings) and presses(settings))):
        return
    rules.constant("gl-farmers", FARMERS)
    count = ["g:= gl-villagers", "s:* sn-food-gatherer-percentage", "c:/ 100", *(["c:max 1"] if at_once else [])]
    rules.rule(["true"], [f"up-modify-goal gl-farmers {each}" for each in count])


def waits_a_while(rules: Rules, enough: str, research: int, *, pressing: bool) -> None:
    """Stop the villagers for a research, on Hard in stretches between which they are trained.

    With the wood or gold of it missing, waiting on would stop them for good (Naval Warfare).
    """
    open_ = f"up-research-status c: {research} == research-available"
    stops = ["set-goal gl-saving 1", "set-goal gl-holding 1"]
    if not pressing:  # Whose attacks do not press keeps the rule that he had.
        rules.rule([enough, open_], stops)
        return
    for goal, number in {"gl-save-until": 435, "gl-save-next": 436}.items():
        rules.constant(goal, number)
    rules.rule(["true"], ["set-goal gl-save-until 0", "set-goal gl-save-next 0", "disable-self"])
    until = [f"up-modify-goal gl-save-until {each}" for each in ("g:= gl-time", f"c:+ {SAVES_FOR}")]
    later = [f"up-modify-goal gl-save-next {each}" for each in ("g:= gl-save-until", f"c:+ {SAVES_FOR}")]
    rules.rule([enough, "up-compare-goal gl-time g:>= gl-save-next", open_], [*until, *later])
    rules.rule(
        [enough, open_, "or (up-compare-goal gl-time g:< gl-save-until) (difficulty >= 2)"],
        stops,
    )


def starved(settings: Settings) -> str:
    """Return the rules of the plain emergency of a weak town, whose shares are those of its sheet otherwise.

    While it has no food for a villager, although it wants one and wood lies there, some cutters gather food (#4326).
    """
    town = settings.get("town", {})
    wood = (*town.get("gather", [100]), 0)[1]
    if not town.get("weak") or wood <= KEPT_AT_WOOD:
        return ""
    part = min(2 * PART, wood - KEPT_AT_WOOD)
    rules = Rules()
    rules.constant("gl-starved", STARVED_GOAL)
    rules.rule(["true"], ["set-goal gl-starved 0", "disable-self"])
    over = [f"or (food-amount >= {ENOUGH}) (wood-amount < {SPENT})"]
    under = [
        f"food-amount < {FOR_ONE}",
        f"wood-amount >= {TO_SPARE}",
        "up-compare-goal gl-villagers g:< gl-villagers-wanted",
    ]
    back = (["goal gl-starved 1", *over], 0, ("-", "+"))
    for facts, now, how in (back, (["goal gl-starved 0", *under], 1, ("+", "-"))):
        moves = [
            f"up-modify-sn sn-{kind}-gatherer-percentage c:{sign} {part}"
            for kind, sign in zip(("food", "wood"), how, strict=True)
        ]
        rules.rule(facts, [*moves, f"set-goal gl-starved {now}"])
    return "\n".join(rules.lines)


def feeding(settings: Settings, waits: list[str]) -> str:
    """Return the rules that give each gatherer of food a Farm, where no berries or animals are left for him (#4286).

    For towns that pay for attacks: what economy.py counts they can only bring with a place to work. Each thing of the
    map that still holds food feeds one of them. Farms are left out of that search by their class, because the game
    counts them as food (see the top of this file).
    """
    town = settings.get("town", {})
    if not presses(settings) or "monument" in town:  # His wood is for the monument.
        return ""
    share = town.get("gather", [100])[0]
    for step in settings.get("army", []):
        share = step.get("gather", [share])[0]
    rules = Rules()
    rules.constant("gl-farms-fed", FED)
    search = [
        "up-full-reset-search",
        "up-set-target-point gl-home-x",
        f"up-filter-distance c: -1 c: {WILD}",
        "up-filter-status c: status-resource c: list-active",
        f"up-find-resource c: food c: {MOST_WILD}",
        "up-filter-status c: status-ready c: list-active",
        f"up-find-resource c: food c: {MOST_WILD}",
        "up-remove-objects search-remote object-data-class == farm-class",
        "up-get-search-state gl-found",
    ]
    rules.rule(["true"], search)
    rules.rule(
        ["true"],
        [
            "up-modify-goal gl-farms-fed g:= gl-villagers",
            f"up-modify-goal gl-farms-fed c:* {share}",
            "up-modify-goal gl-farms-fed c:/ 100",
            "up-modify-goal gl-farms-fed g:- gl-found-others",
        ],
    )
    rules.rule(
        [
            *waits,
            "up-compare-goal gl-farms g:< gl-farms-fed",
            f"wood-amount >= {FARM_NOW}",
            "up-pending-objects c: farm-first < 2",
            "can-build farm-first",
        ],
        ["build farm-first"],
    )
    return "\n".join(rules.lines).strip("\n")
