"""Everything a run is made from, and what is still missing for one."""

from collections.abc import Sequence
from dataclasses import dataclass

from crucible.goals import GOALS
from crucible.melee.model import Kind
from crucible.melee.pool import Modifier, Opponent, Pool
from crucible.melee.prices import Prices
from crucible.mixing.prices import Prices as MixPrices
from crucible.mixing.stock import Stock
from crucible.run.prices import Boss, RunPrices


@dataclass(frozen=True)
class Rules:
    """The pool and the numbers of the Grand Melee, those of a run, and what mixing can give."""

    pool: Pool
    prices: Prices
    run: RunPrices
    mixing: MixPrices
    stock: Stock | None = None  # without one no piece was seen


def possibilities(pool: Pool) -> list[Modifier]:
    """Give the rules that take a possibility: the Globals that name the plan they ask for."""
    return [each for each in pool.modifiers if each.plan]


def fits_boss(found: Opponent, boss: Boss, pool: Pool) -> bool:
    """Say whether this enemy was seen with everything that makes the boss, and all of it is offered."""
    offered = any(each.id == boss.curse for each in pool.modifiers) and any(each.id == boss.goal for each in pool.goals)
    return offered and boss.goal in found.seen and boss.curse in found.seen


def _short(have: int, need: int, what: str) -> Sequence[str]:
    return [f"{need - have} of {need} {what} missing."] if have < need else []


def _seen_by(pool: Pool, key: str) -> int:
    return sum(key in each.seen for each in pool.opponents)


def _ruled_short(rules: Rules) -> Sequence[str]:
    """Each battle with a rule needs one of its own that all its computer players share."""
    computers = sorted((min(rung.players) - 1 for rung in rules.run.rungs if rung.rule), reverse=True)
    counts = [_seen_by(rules.pool, each.id) for each in possibilities(rules.pool)]
    short = [place - sum(count >= needed for count in counts) for place, needed in enumerate(computers, start=1)]
    if max(short, default=0) <= 0:
        return []
    lack = f"{max(short)} of {len(computers)} rules that take a possibility are missing"
    return [f"{lack}: a rule counts when {computers[-1]} or more enemies were seen with it, as a battle shares it."]


def _boss_short(rules: Rules) -> Sequence[str]:
    """The boss fights with at least one more, and all of them must have been seen with his goal."""
    pool, run = rules.pool, rules.run
    computers = max(2, min(min(rung.players) for rung in run.rungs if rung.boss) - 1)
    for boss in run.bosses:
        if any(fits_boss(each, boss, pool) for each in pool.opponents) and _seen_by(pool, boss.goal) >= computers:
            return []
    named = " or ".join(f"{GOALS[boss.goal].name} and {boss.curse}" for boss in run.bosses)
    return [f"The boss is missing: it takes an enemy seen with {named}, and {computers} seen with the goal."]


def missing(rules: Rules) -> tuple[str, ...]:
    """Say what a run still lacks, or nothing. Only what a match has shown counts (rules 6 and 9 of the plan)."""
    pool, run = rules.pool, rules.run
    civs = max(max(rung.players) for rung in run.rungs) - 1
    cards = sum(each.kind is Kind.BOON for each in pool.modifiers) + (len(rules.stock.offered) if rules.stock else 0)
    # A pick after each battle but the last uses up at most one, and a battle's own Boons are never cards.
    enough = run.cards + len(run.rungs) - 2 + max(int(count) for count in rules.prices.boons)
    return (
        *_short(len(pool.opponents), civs, "enemy civilizations are"),
        *_boss_short(rules),
        *_ruled_short(rules),
        *_short(cards, enough, "Boons or pieces to pick from are"),
    )
