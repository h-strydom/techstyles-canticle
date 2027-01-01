"""What the player does, and what a result changes. Each takes a save and gives the new one."""

from dataclasses import dataclass, replace

from crucible.battle import new_mark
from crucible.field import YOU
from crucible.melee import items
from crucible.melee.fought import Fought, Taken
from crucible.melee.items import Item
from crucible.melee.model import Rolled, Setup
from crucible.melee.pay import Reward, lost, won
from crucible.melee.pool import Pool
from crucible.melee.prices import DIFFICULTIES, Prices
from crucible.melee.purse import paid_into
from crucible.melee.roll import NothingToOfferError, roll
from crucible.melee.save import Save
from crucible.report import Tally
from crucible.report_numbers import KILLER


@dataclass(frozen=True)
class Result:
    """What the game said at the end of the load with this mark."""

    mark: int
    won: bool
    defeated: tuple[bool, ...] = ()  # for each enemy, whether he fell while you stood
    difficulty: str = ""  # as the game was played, or nothing when it did not say
    played: str = ""  # when the result was seen
    report: int = 0  # the version of the report that said it
    length: int | None = None
    players: tuple[Tally, ...] = ()


def chaos_max(save: Save, prices: Prices) -> int:
    """Give the highest Chaos that is open."""
    return save.potential_max // prices.chaos_every


def levels(save: Save, prices: Prices) -> tuple[int, int]:
    """Give the Potential and the Chaos that the player has chosen."""
    top = save.potential_max
    return top if save.potential is None else min(save.potential, top), min(save.chaos, chaos_max(save, prices))


def set_levels(save: Save, pool: Pool, prices: Prices, potential: int, chaos: int) -> Save:
    """Choose Potential and Chaos, and give the battle that is shown what they make of it.

    The highest Potential is chosen as such, so that a win that opens more moves it along.

    Raises:
        ValueError: one of them is not open yet.
    """
    if not (0 <= potential <= save.potential_max and 0 <= chaos <= chaos_max(save, prices)):
        raise ValueError(f"Potential {potential} with Chaos {chaos} is not open yet.")
    save = replace(save, potential=None if potential == save.potential_max else potential, chaos=chaos)
    old = save.current
    if old is None:
        return save
    setup = Setup(old.seed, old.difficulty, potential, old.number, chaos=chaos)
    return replace(save, current=roll(pool, prices, setup))


def roll_next(save: Save, pool: Pool, prices: Prices, setup: Setup) -> Save:
    """Roll a new battle, free and as often as wanted. The one before is kept.

    Raises:
        ValueError: this Potential or Chaos is not open yet.
        NothingToOfferError: the pool has no civilization for an enemy, or is test data.
    """
    if pool.test:
        raise NothingToOfferError("Test data was not seen in the game.")
    if not 0 <= setup.potential <= save.potential_max:
        raise ValueError(f"Potential {setup.potential} is not open yet.")
    if setup.chaos > chaos_max(save, prices):
        raise ValueError(f"Chaos {setup.chaos} is not open yet.")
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

    Each load gets a mark of its own, so a match that was loaded before and is still open counts for nothing.

    Raises:
        ValueError: no battle was rolled, or a battle of the Crucible is out.
    """
    if save.current is None:
        raise ValueError("No battle was rolled.")
    if save.run and save.run.mark:  # both would be written to one scenario and read from one report
        raise ValueError("A battle of the Crucible is out. Finish or give up that one first.")
    return replace(save, playing=save.current, playing_as=None, mark=new_mark())


def load_again(save: Save) -> Save:
    """Take the battle that is out into the game once more, as it was. The load before counts for nothing then."""
    return replace(save, mark=new_mark())


def _kings_taken(battle: Rolled, taken: Taken, players: tuple[Tally, ...]) -> list[int]:
    """Name the places of the enemies whose King you killed, once for each draw that this pays."""
    enemies = players[1 + bool(battle.ally) :]
    return [place for place, each in enumerate(enemies) if each.numbers.get(KILLER) == YOU] * taken.king_draws


def which(save: Save, rewards: list[Reward], offered: tuple[Item, ...]) -> tuple[list[Reward], dict[str, str]]:
    """Say which item each draw of one brought. Give the rewards so, and what is owned after them."""
    catalogue, owned, found = items.load(), dict(save.owned), list[Reward]()
    for each in rewards:
        if each.item is None:
            found.append(each)
            continue
        drawn = items.draw(
            catalogue,
            offered,
            owned,
            seed=each.item.seed,
            difficulty=each.item.difficulty,
            potential=each.item.potential,
            certain=each.sure,
        )
        if not drawn.item:
            found.append(Reward("shards", drawn.shards, each.civ, by=each.by))
            continue
        owned[drawn.item] = drawn.rarity
        found.append(replace(each, item=replace(each.item, id=drawn.item, rarity=drawn.rarity)))
    return found, owned


def settle(save: Save, result: Result, prices: Prices, offered: tuple[Item, ...] = ()) -> tuple[Save, list[Reward]]:
    """Count a result once, and pay it. A result of another load changes nothing.

    `offered` are the items that can be drawn; a draw of an item pays Shards when there is none to give.
    """
    battle = save.playing
    if battle is None or result.mark != save.mark:
        return save, []
    if result.difficulty in DIFFICULTIES:  # it is chosen in the game, and the pay follows what was played
        battle = replace(battle, difficulty=result.difficulty)
    taken = save.playing_as or Taken()
    more = _kings_taken(battle, taken, result.players)
    if result.won:
        rewards = won(battle, prices, dry=save.dry, more=more)
    else:
        rewards = lost(battle, prices, defeated=result.defeated, more=more)
    rewards, owned = which(save, rewards, offered)
    record = Fought(
        rolled=battle,
        taken=taken,
        won=result.won,
        played=result.played,
        defeated=result.defeated,
        paid=tuple(rewards),
        report=result.report,
        length=result.length,
        players=result.players,
    )
    found_item = any(each.item for each in rewards)
    wins = save.wins + result.won
    highest = result.won and battle.potential == save.potential_max
    opens = prices.potential_opens[battle.difficulty] if highest else 0
    after = replace(
        paid_into(save, rewards),
        owned=owned,
        playing=None,
        playing_as=None,
        battles=(*save.battles, record),
        current=None if save.current and save.current.number == battle.number else save.current,
        previous=None if save.previous and save.previous.number == battle.number else save.previous,
        potential_max=save.potential_max + opens,
        dry=0 if found_item else save.dry + result.won,
        won=save.won + result.won,
        lost=save.lost + (not result.won),
        wins=wins % prices.wins_for_a_run,
        runs=save.runs + wins // prices.wins_for_a_run,
    )
    return after, rewards
