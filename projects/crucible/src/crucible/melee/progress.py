"""What the player does, and what a result changes. Each takes a save and gives the new one."""

from collections.abc import Mapping
from dataclasses import dataclass, replace

from crucible.melee.model import Setup
from crucible.melee.pay import Reward, lost, won
from crucible.melee.pool import Pool
from crucible.melee.prices import DIFFICULTIES, Prices
from crucible.melee.roll import roll
from crucible.melee.save import Save


@dataclass(frozen=True)
class Result:
    """What the game said at the end of the battle with this number."""

    number: int
    won: bool
    down: int = 0  # enemies that you brought down
    fought: bool = False  # whether you brought anything of an enemy down


def roll_next(save: Save, pool: Pool, prices: Prices, setup: Setup) -> Save:
    """Roll a new battle, free and as often as wanted. The one before is kept.

    Raises:
        ValueError: this Potential is not open yet.
        NothingToOfferError: the pool has no civilization for an enemy.
    """
    if not 0 <= setup.potential <= save.potential_max:
        raise ValueError(f"Potential {setup.potential} is not open yet.")
    found = roll(pool, prices, replace(setup, number=save.rolls + 1))
    return replace(save, rolls=save.rolls + 1, current=found, previous=save.current)


def bring_back(save: Save) -> Save:
    """Swap the battle with the one before it."""
    if save.previous is None:
        return save
    return replace(save, current=save.previous, previous=save.current)


def set_difficulty(save: Save, difficulty: str) -> Save:
    """Change the difficulty of the battle that is shown. The rest of it stays.

    Raises:
        ValueError: there is no such difficulty.
    """
    if difficulty not in DIFFICULTIES:
        raise ValueError(f"No difficulty {difficulty}.")
    if save.current is None:
        return save
    return replace(save, current=replace(save.current, difficulty=difficulty))


def start(save: Save) -> Save:
    """Take the shown battle into the game. A later change of it does not reach the one that is played.

    Raises:
        ValueError: no battle was rolled.
    """
    if save.current is None:
        raise ValueError("No battle was rolled.")
    return replace(save, playing=save.current)


def _paid_into(purse: Mapping[str, int], rewards: list[Reward]) -> dict[str, int]:
    found = dict(purse)
    for each in rewards:
        name = f"{each.kind}:{each.civ}" if each.civ else each.kind
        found[name] = found.get(name, 0) + each.amount
    return found


def settle(save: Save, result: Result, prices: Prices) -> tuple[Save, list[Reward]]:
    """Count a result once, and pay it. A result of any other battle than the one in the game changes nothing."""
    battle = save.playing
    if battle is None or battle.number != result.number:
        return save, []
    rewards = won(battle, prices) if result.won else lost(battle, prices, down=result.down, fought=result.fought)
    wins = save.wins + result.won
    opens = result.won and battle.potential == save.potential_max
    return replace(
        save,
        playing=None,
        current=None if save.current and save.current.number == battle.number else save.current,
        previous=None if save.previous and save.previous.number == battle.number else save.previous,
        potential_max=save.potential_max + opens,
        won=save.won + result.won,
        lost=save.lost + (not result.won),
        wins=wins % prices.wins_for_a_run,
        runs=save.runs + wins // prices.wins_for_a_run,
        purse=_paid_into(save.purse, rewards),
    ), rewards
