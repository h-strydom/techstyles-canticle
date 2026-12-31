"""The pick of one boon after a win, for this run only. A wild one is in some picks, never more than one."""

import random
from dataclasses import replace

from crucible.civs.load import load
from crucible.melee.curses import chosen
from crucible.melee.model import Chosen, Kind, Rolled
from crucible.melee.pool import Modifier
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.yours import Yours, yours
from crucible.run.model import Run
from crucible.run.rules import Rules
from crucible.run.wild import GREEDY, RULE_BOONS, TRADE_IN, offerable, rule_boons

_FOR_A_TRADE = 3  # picks for the one boon that Trade-In takes


def boons(rules: Rules) -> list[Modifier]:
    """Give all boons that a run can have."""
    return [*(each for each in rules.pool.modifiers if each.kind is Kind.BOON), *rule_boons()]


def offerable_now(rules: Rules, run: Run, mine: Yours) -> list[Modifier]:
    """Give the boons that a pick of this run can hold now: none that it has, lost or banned."""
    every = boons(rules)
    hand = [each for each in every if each.id in {picked.id for picked in run.picks}]
    had = {each.id for each in run.picks} | set(run.banned) | set(run.gone)
    catalogue = load()
    top = run.battles[min(run.stage, len(run.battles) - 1)].difficulty == DIFFICULTIES[-1]
    if run.stage >= len(run.battles) - 1:  # after the last pick there is no further one for Greedy to give
        had |= {GREEDY}
    return [each for each in every if each.id not in had and offerable(catalogue, each, hand, mine, at_the_highest=top)]


def cards(rules: Rules, run: Run) -> tuple[Chosen, ...]:
    """Deal the boons to pick from. A wild one is in some picks, never more than one."""
    further = f":{len(run.picks)}:{len(run.gone)}" if run.cards or run.more else ""
    rng = random.Random(f"{run.seed}:cards:{run.stage}{further}")
    free = offerable_now(rules, run, yours(run.mixing, rules.stock))
    shown = rules.run.allowed(run.upgrades, "boons_offered") + run.extra_boons
    wild = [each for each in free if each.wild]
    common = [each for each in free if not each.wild]
    one = [rng.choice(wild)] if wild and rng.randrange(100) < rules.run.wild_percent else []
    found = one + rng.sample(common, min(shown - len(one), len(common)))
    rng.shuffle(found)
    return tuple(chosen(each) for each in found)


def offer_of(run: Run) -> int:
    """Give the number of the offer that waits. Each pick raises it, so no two offers of a run share one."""
    return len(run.picks) + len(run.gone) + len(run.banned)


def picked(rules: Rules, run: Run, place: int) -> Run:
    """Take one of the boons that wait, and deal the next ones where more picks follow."""
    taken = run.cards[place]
    picks, gone, more = (*run.picks, taken), run.gone, run.more
    if taken.id == TRADE_IN:
        lost = random.Random(f"{run.seed}:trade:{run.stage}").choice(run.picks)
        picks = tuple(each for each in picks if each.id != lost.id)
        gone, more = (*gone, lost.id), more + _FOR_A_TRADE
    after = replace(run, cards=(), picks=picks, gone=gone, more=more)
    if not more:
        return after
    return replace(after, cards=cards(rules, after), more=more - 1)


def with_boons(battle: Rolled, run: Run) -> Rolled:
    """Add the boons that were picked to the battle, without those that only change the run."""
    return replace(battle, boons=(*battle.boons, *(each for each in run.picks if each.id not in RULE_BOONS)))
