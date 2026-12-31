"""What the player does with a run, and what a result changes. Each takes a save and gives the new one.

A run that is due stays due until it has ended. No result, no change: a fault of ours costs neither a battle nor a
run. Lost battles end the run, as many as `data/run.json` says, and what was won before stays paid.
"""

from dataclasses import replace

from crucible.battle import new_mark
from crucible.civs.model import VERSIONS
from crucible.feats import pay as feats
from crucible.melee.glory import with_upgrades
from crucible.melee.model import Item, Rolled
from crucible.melee.pay import Reward, lost, won
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.progress import Result
from crucible.melee.purse import paid_into
from crucible.melee.roll import NothingToOfferError
from crucible.melee.save import Save
from crucible.melee.yours import Yours, yours
from crucible.mixing.have import have, main_civ
from crucible.mixing.model import Mixing
from crucible.run.deal import deal
from crucible.run.lapsed import Changes, LapsedError, adjusted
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
    """Give your version of your main civilization, apart from the others."""
    civ = main_civ(mixing)
    mix = mixing.of(civ)
    # A borrowed piece comes as far as Finer Pieces lets it, also here.
    finest = VERSIONS.index(have(mixing, frozenset()).finest)
    borrowed = {swap.piece for swap in mix.swaps}
    raised = {
        key: VERSIONS[min(VERSIONS.index(version), finest)] if key in borrowed else version
        for key, version in mixing.raised.items()
    }
    return replace(mixing, civ=civ, mixes=(mix,), raised=raised, beaten={}, unlocked=(), main="")


def play(save: Save) -> Save:
    """Take the next battle of the run into the game, or the same one once more. The first time starts the run.

    Each load gets a mark of its own, so an earlier one that is still open counts for nothing.

    Raises:
        ValueError: there is no open run, a card waits to be picked, or a Grand Melee battle is out.
    """
    run = _run(save)
    if save.playing is not None:
        raise ValueError("A battle of the Grand Melee is out. Finish or give up that one first.")
    if run.cards:
        raise ValueError("Pick a card first.")
    mixing = run.mixing if run.started else _own_civilization(save.mixing)
    started = save.runs_started + (not run.started)
    return replace(save, runs_started=started, run=replace(run, started=True, mixing=mixing, mark=new_mark()))


def drop(save: Save) -> Save:
    """Give up waiting for the battle that is out, when the game will never say how it ended. It costs nothing."""
    return replace(save, run=replace(save.run, mark=0)) if save.run else save


def as_played(save: Save, rules: Rules) -> tuple[Rolled, Yours, Changes]:
    """Give the next battle with what was picked, for `battle_of`, and what of it is not offered any more.

    The pay follows the battle as it was shown.

    Raises:
        ValueError: there is no open run.
        LapsedError: the battle cannot be played any more; `withdraw` ends the run.
    """
    run = _run(save)
    mixing = run.mixing if run.started else _own_civilization(save.mixing)
    battle = with_boons(run.battles[run.stage], run)
    found, changes = adjusted(battle, rules.pool, f"{run.seed}:{run.stage}")
    return found, with_upgrades(yours(mixing, rules.stock), save), changes


def withdraw(save: Save, rules: Rules) -> Save:
    """End a run whose next battle cannot be played any more. It was not the player's doing, so it stays due.

    A run that can be played stays as it is.
    """
    if save.run is None:
        return save
    try:
        _ = as_played(save, rules)
    except LapsedError:
        return replace(save, run=None)
    return save


def pick(save: Save, stage: int, place: int) -> Save:
    """Take one of the cards that wait after `stage` wins. A pick for another stage changes nothing."""
    run = save.run
    if run is None or stage != run.stage or not 0 <= place < len(run.cards):
        return save
    card = run.cards[place]
    mixing = taken(run.mixing, card) if card.piece else run.mixing
    return replace(save, run=replace(run, mixing=mixing, cards=(), picks=(*run.picks, card)))


def _share(rewards: list[Reward], percent: int) -> list[Reward]:
    """Give the part of the Grand Melee's pay that a run pays. An item is whole, and nothing drops to nothing."""
    return [each if each.item else replace(each, amount=max(1, each.amount * percent // 100)) for each in rewards]


def _ended(save: Save) -> Save:
    return replace(save, run=None, runs=save.runs - 1)


def settle(save: Save, result: Result, rules: Rules) -> tuple[Save, list[Reward]]:
    """Count a result of the run's battle once, and pay it with the feats that it reaches."""
    run = save.run
    if run is None or not run.mark or result.mark != run.mark:
        return save, []
    battle = run.battles[run.stage]
    if result.difficulty in DIFFICULTIES:  # it is chosen in the game, and the pay follows what was played
        battle = replace(battle, difficulty=result.difficulty)
    if not result.won:
        full = lost(battle, rules.prices, defeated=result.defeated)
        rewards = _share(full, rules.run.pay_percent)
        paid = paid_into(save, rewards)
        if run.lost + 1 >= rules.run.losses_to_end:
            return feats.paid(_ended(paid)), rewards
        return feats.paid(replace(paid, run=replace(run, lost=run.lost + 1, mark=0))), rewards
    rewards = _share(won(battle, rules.prices), rules.run.pay_percent)
    easiest = min(run.easiest or battle.difficulty, battle.difficulty, key=DIFFICULTIES.index)
    after = replace(run, stage=run.stage + 1, mark=0, easiest=easiest)
    if after.stage == len(run.battles):
        rewards.append(Reward("item", 1, item=Item(run.seed, easiest, battle.potential)))
        rewards.append(Reward("crowns", rules.run.crowns[easiest]))
        ended = replace(_ended(paid_into(save, rewards)), runs_finished=save.runs_finished + 1)
        return feats.paid(ended), rewards
    after = replace(after, cards=cards(rules, after))
    return feats.paid(paid_into(replace(save, run=after), rewards)), rewards
