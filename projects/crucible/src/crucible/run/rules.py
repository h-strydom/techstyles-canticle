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


def missing(rules: Rules) -> tuple[str, ...]:
    """Say what a run still lacks, or nothing. Only what a match has shown counts (rules 6 and 9 of the plan)."""
    pool, run = rules.pool, rules.run
    civs = max(max(rung.players) for rung in run.rungs) - 1
    seen = [each for each in possibilities(pool) if any(each.id in found.seen for found in pool.opponents)]
    cards = sum(each.kind is Kind.BOON for each in pool.modifiers) + (len(rules.stock.offered) if rules.stock else 0)
    # A pick after each battle but the last, and each uses up at most one card for the next.
    enough = run.cards + len(run.rungs) - 2
    bosses = [boss for boss in run.bosses if any(fits_boss(found, boss, pool) for found in pool.opponents)]
    named = " or ".join(f"{GOALS[boss.goal].name} and {boss.curse}" for boss in run.bosses)
    return (
        *_short(len(pool.opponents), civs, "enemy civilizations are"),
        *([] if bosses else [f"The boss is missing: no enemy was seen with {named}."]),
        *_short(len(seen), sum(rung.rule for rung in run.rungs), "rules that take a possibility are"),
        *_short(cards, enough, "Boons or pieces to pick from are"),
    )
