"""What the player does with a run, and what a result changes. Each takes a save and gives the new one.

A run that is due stays due until it has ended. No result, no change: a fault of ours costs neither a battle nor a
run. One lost battle ends the run, and what was won before stays paid.
"""

from dataclasses import replace

from crucible.battle import new_mark
from crucible.melee.model import Item, Rolled
from crucible.melee.pay import Reward, lost, won
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.progress import Result, paid_into
from crucible.melee.roll import NothingToOfferError
from crucible.melee.save import Save
from crucible.melee.yours import FIRST, Yours, yours
from crucible.mixing.model import Mix, Mixing
from crucible.run.deal import deal
from crucible.run.model import Run
from crucible.run.picks import cards, taken, with_boons
from crucible.run.rules import Rules


def _run(save: Save) -> Run:
    if save.run is None:
        raise ValueError("No run is open.")
    return save.run


def open_run(save: Save, rules: Rules, seed: int) -> Save:
    """Roll the run that is due, so that all of it can be seen. An open one stays as it is, whatever the seed.

    Raises:
        ValueError: no run is due.
        NothingToOfferError: too little was seen to fill a run, or the pool is test data. Nothing is used up.
    """
    if save.run is not None:
        return save
    if save.runs < 1:
        raise ValueError("No run is due. Wins in the Grand Melee open one.")
    if rules.pool.test:
        raise NothingToOfferError("Test data was not seen in the game.")
    battles, boss = deal(rules, seed)
    return replace(save, run=Run(seed=seed, boss=boss, battles=battles))


def set_difficulty(save: Save, difficulty: str) -> Save:
    """Change the difficulty of the whole run, until it is started.

    Raises:
        ValueError: there is no open run or no such difficulty, or the run was started.
    """
    run = _run(save)
    if run.started or difficulty not in DIFFICULTIES:
        raise ValueError(f"The difficulty of this run cannot be set to {difficulty}.")
    battles = tuple(replace(each, difficulty=difficulty) for each in run.battles)
    return replace(save, run=replace(run, battles=battles))


def _own_civilization(mixing: Mixing) -> Mixing:
    """Give the mix that is in use, or the civilization that everybody starts with, apart from the other mixes."""
    mix = mixing.mixes[mixing.current] if mixing.mixes else Mix(FIRST)
    return Mixing(seed=mixing.seed, mixes=(mix,), owned=mixing.owned)


def play(save: Save) -> Save:
    """Take the next battle of the run into the game, or the same one once more. The first time starts the run.

    Each load gets a mark of its own, so an earlier one that is still open counts for nothing.

    Raises:
        ValueError: there is no open run, or a card waits to be picked.
    """
    run = _run(save)
    if run.cards:
        raise ValueError("Pick a card first.")
    mixing = run.mixing if run.started else _own_civilization(save.mixing)
    return replace(save, run=replace(run, started=True, mixing=mixing, mark=new_mark()))


def as_played(save: Save, rules: Rules) -> tuple[Rolled, Yours]:
    """Give the next battle with what was picked, for `battle_of`. The pay follows the battle as it was shown.

    Raises:
        ValueError: there is no open run.
    """
    run = _run(save)
    mixing = run.mixing if run.started else _own_civilization(save.mixing)
    return with_boons(run.battles[run.stage], run), yours(mixing, rules.stock)


def pick(save: Save, stage: int, place: int) -> Save:
    """Take one of the cards that wait after `stage` wins. A pick for another stage changes nothing."""
    run = save.run
    if run is None or stage != run.stage or not 0 <= place < len(run.cards):
        return save
    card = run.cards[place]
    mixing = taken(run.mixing, card) if card.piece else run.mixing
    return replace(save, run=replace(run, mixing=mixing, cards=(), picks=(*run.picks, card)))


def _share(rewards: list[Reward], percent: int) -> list[Reward]:
    """Give the part of the Grand Melee's pay that a run pays. An item is whole or not at all."""
    found: list[Reward] = []
    for each in rewards:
        amount = each.amount if each.item else each.amount * percent // 100
        if each.kind == "glory":
            amount = max(1, amount)
        if amount:
            found.append(replace(each, amount=amount))
    return found


def _ended(save: Save) -> Save:
    return replace(save, run=None, runs=save.runs - 1)


def settle(save: Save, result: Result, rules: Rules) -> tuple[Save, list[Reward]]:
    """Count a result of the run's battle once, and pay it. A result of any other load changes nothing."""
    run = save.run
    if run is None or not run.mark or result.mark != run.mark:
        return save, []
    battle = run.battles[run.stage]
    if result.difficulty in DIFFICULTIES:  # it is chosen in the game, and the pay follows what was played
        battle = replace(battle, difficulty=result.difficulty)
    if not result.won:
        full = lost(battle, rules.prices, broken=result.broken, defeated=result.defeated)
        rewards = _share(full, rules.run.pay_percent)
        return _ended(paid_into(save, rewards)), rewards
    rewards = _share(won(battle, rules.prices), rules.run.pay_percent)
    after = replace(run, stage=run.stage + 1, mark=0)
    if after.stage == len(run.battles):
        rewards.append(Reward("item", 1, item=Item(run.seed, battle.difficulty, battle.potential)))
        return _ended(paid_into(save, rewards)), rewards
    after = replace(after, cards=cards(rules, after))
    return paid_into(replace(save, run=after), rewards), rewards
