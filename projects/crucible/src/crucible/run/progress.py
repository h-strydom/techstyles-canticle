"""What the player does with a run, and what a result changes. Each takes a save and gives the new one.

A run that is due stays due until it has ended. No result, no change: a fault of ours costs neither a battle nor a
run. A lost battle ends a run that has no life left, and what was won before stays paid.
"""

import random
from dataclasses import replace

from crucible.achievements.held import kept
from crucible.battle import new_mark
from crucible.feats import pay as feats
from crucible.melee import crown, field_map, items
from crucible.melee.fought import Fought, Taken
from crucible.melee.glory import earned, with_upgrades
from crucible.melee.model import Enemy, Item, Rolled
from crucible.melee.pay import Reward, lost, won
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.progress import Result, which
from crucible.melee.purse import paid_into
from crucible.melee.roll import NothingToOfferError
from crucible.melee.save import Save
from crucible.melee.yours import Yours, yours
from crucible.mixing.have import main_civ
from crucible.mixing.model import Mixing
from crucible.run.deal import anew, deal, fault, keeping_maps
from crucible.run.lapsed import Changes, LapsedError, adjusted
from crucible.run.model import Run
from crucible.run.picks import cards, picked, with_boons
from crucible.run.rules import Rules
from crucible.run.wild import GREEDY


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
    if save.prizes:
        raise ValueError("Pick your item of the last run first.")
    if save.runs < 1:
        raise ValueError("No run is due. Wins in the Grand Melee open one.")
    if rules.pool.test:
        raise NothingToOfferError("Test data was not seen in the game.")
    theme, battles = deal(rules, seed)
    run = Run(seed=seed, theme=theme.id, battles=battles, upgrades=dict(save.upgrades))
    return replace(save, run=replace(run, extra_boons=earned(save).boons))


def set_difficulty(save: Save, difficulty: str) -> Save:
    """Change the difficulty of the whole run, until it is started.

    Raises:
        ValueError: there is no open run or no such difficulty, or the run was started.
    """
    run = _run(save)
    if run.started or difficulty not in DIFFICULTIES:
        raise ValueError(f"The difficulty of this run cannot be set to {difficulty}.")
    battles = tuple(replace(each, difficulty=difficulty) for each in run.battles)
    return replace(save, run=with_room(replace(run, battles=battles)))


def _own_civilization(mixing: Mixing) -> Mixing:
    """Give your version of your main civilization, apart from the others."""
    civ = main_civ(mixing)
    return replace(mixing, civ=civ, mixes=(mixing.of(civ),), beaten={}, unlocked=(), main="")


def _worn(save: Save, rules: Rules) -> tuple[tuple[str, str], ...]:
    """Give the items that are worn, each with its rarity."""
    return items.in_battle(crown.listed(save), rules.items, save.owned, save.worn)


def make_sure(save: Save, rules: Rules) -> Save:
    """Roll the next battle anew inside its theme when it cannot be made, at no cost.

    When none of the others can be made either, the run ends and stays due.
    """
    run = _run(save)
    found, mine, _ = as_played(save, rules)
    if not fault(rules, found, mine):
        return save
    theme = next(each for each in rules.themes if each.id == run.theme)
    others = anew(rules, theme, run.battles[run.stage], run.stage, run.seed)
    for battle in keeping_maps(run.battles, run.stage, others):
        kept = replace(battle, enemies=tuple(_unstruck(each, run.struck) for each in battle.enemies))
        battles = (*run.battles[: run.stage], kept, *run.battles[run.stage + 1 :])
        redone = run.redone if run.stage in run.redone else (*run.redone, run.stage)
        other = replace(save, run=replace(run, battles=battles, redone=redone))
        found, mine, _ = as_played(other, rules)
        if not fault(rules, found, mine):
            return other
    return replace(save, run=None)


def _unstruck(enemy: Enemy, struck: tuple[str, ...]) -> Enemy:
    return replace(enemy, curses=tuple(each for each in enemy.curses if each.id not in struck))


def play(save: Save, rules: Rules) -> Save:
    """Take the next battle of the run into the game, or the same one once more. The first time starts the run.

    Each load gets a mark of its own, so an earlier one that is still open counts for nothing. A battle that cannot be
    made is rolled anew first, see `make_sure`.

    Raises:
        ValueError: there is no open run, a card waits to be picked, or a Grand Melee battle is out.
    """
    run = _run(save)
    if save.playing is not None:
        raise ValueError("A battle of the Grand Melee is out. Finish or give up that one first.")
    if run.cards:
        raise ValueError("Pick a card first.")
    save = make_sure(save, rules)
    if save.run is None:
        return save
    run = save.run
    mixing = run.mixing if run.started else _own_civilization(save.mixing)
    worn = run.worn if run.started else _worn(save, rules)
    started = save.runs_started + (not run.started)
    after = replace(run, started=True, mixing=mixing, worn=worn, mark=new_mark())
    return replace(save, runs_started=started, run=after)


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
    battle = replace(battle, difficulty=next_difficulty(run))
    theme = next((each for each in rules.themes if each.id == run.theme), None)
    found, changes = adjusted(battle, rules.pool, f"{run.seed}:{run.stage}", theme.civs if theme else ())
    worn = run.worn if run.started else _worn(save, rules)
    offered = {each.id for each in rules.items}
    listed = items.by_name(items.load())
    gone = tuple(listed[name].name for name, _ in worn if name not in offered and name in listed)
    worn = tuple((name, rarity) for name, rarity in worn if name in offered)
    mine = with_upgrades(yours(mixing, rules.stock), save, items.effects_of(items.load(), worn))
    changes = replace(changes, left_out=(*changes.left_out, *gone))
    mine = crown.with_crowns(mine, save)
    return found, mine, changes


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


def pick(save: Save, stage: int, place: int, rules: Rules) -> Save:
    """Take one of the cards that wait after `stage` wins. A pick for another stage changes nothing."""
    run = save.run
    if run is None or stage != run.stage or not 0 <= place < len(run.cards):
        return save
    return replace(save, run=with_room(picked(rules, run, place)))


def claim(save: Save, place: int, rules: Rules) -> Save:
    """Take one of the items that wait at the end of a run. Without one that waits, nothing changes."""
    if not 0 <= place < len(save.prizes):
        return save
    rewards, owned = which(save, [Reward("item", 1, item=save.prizes[place], sure=True)], rules.items)
    return kept(feats.paid(replace(paid_into(save, rewards), owned=owned, prizes=())))


ALL_IN_SPENT = -1  # All In was fought and lost, and the battle is still to be won


def raised(difficulty: str) -> str:
    """Give the difficulty one step higher, or the highest."""
    return DIFFICULTIES[min(DIFFICULTIES.index(difficulty) + 1, len(DIFFICULTIES) - 1)]


def _greedy(run: Run) -> bool:
    return any(each.id == GREEDY for each in run.picks)


def asked(run: Run, difficulty: str) -> str:
    """Give the difficulty of a battle with the price of Greedy, which holds for every battle that is left."""
    return raised(difficulty) if _greedy(run) else difficulty


def next_difficulty(run: Run) -> str:
    """Give the difficulty that the next battle is to be played on, with all that raises it."""
    found = asked(run, run.battles[run.stage].difficulty)
    return raised(found) if run.all_in == run.stage + 1 else found


def chosen_difficulty(run: Run, shown: str) -> str:
    """Give the difficulty to set on the run, so that the next battle shows `shown`.

    Greedy and All In on that battle each raise what is set by a step.
    """
    steps = _greedy(run) + (run.all_in == run.stage + 1)
    return DIFFICULTIES[max(DIFFICULTIES.index(shown) - steps, 0)]


def has_room(run: Run, place: int) -> bool:
    """Say whether All In could play this battle a step higher."""
    found = asked(run, run.battles[place].difficulty)
    return raised(found) != found


def with_room(run: Run) -> Run:
    """Take All In off a battle that is still to come and that it cannot raise any more. It is then not spent."""
    if run.all_in > run.stage and not has_room(run, run.all_in - 1):
        return replace(run, all_in=0)
    return run


def _share(rewards: list[Reward], percent: int) -> list[Reward]:
    """Give the part of the Grand Melee's pay that a run pays. An item is whole, and nothing drops to nothing."""
    return [each if each.item else replace(each, amount=max(1, each.amount * percent // 100)) for each in rewards]


def _ended(save: Save) -> Save:
    return replace(save, run=None, runs=save.runs - 1)


def _cleared(save: Save, run: Run, item: Item, rules: Rules, rewards: list[Reward]) -> tuple[Save, list[Reward]]:
    """End a run that was won: Crowns, and an item or the pick of one."""
    count = rules.run.allowed(run.upgrades, "items")
    crowns = Reward("crowns", rules.run.crowns[item.difficulty] + earned(save).crowns)
    if count == 1:
        drawn, owned = which(save, [*rewards, Reward("item", 1, item=item, sure=True)], rules.items)
        rewards = [*drawn, crowns]
        return _ended(replace(paid_into(save, rewards), owned=owned)), rewards
    rewards.append(crowns)
    rng = random.Random(f"{run.seed}:items")
    prizes = (item, *(replace(item, seed=rng.randrange(1, 10**9)) for _ in range(count - 1)))
    return replace(_ended(paid_into(save, rewards)), prizes=prizes), rewards


def _paid(run: Run, result: Result, rules: Rules) -> tuple[Rolled, list[Reward]]:
    """Give the battle that pays and its pay. All In doubles it, when it was played one step higher."""
    battle = run.battles[run.stage]
    battle = replace(battle, difficulty=asked(run, battle.difficulty))
    played = result.difficulty if result.difficulty in DIFFICULTIES else ""
    twice = run.all_in == run.stage + 1 and bool(played) and has_room(run, run.stage)
    twice = twice and DIFFICULTIES.index(played) >= DIFFICULTIES.index(raised(battle.difficulty))
    if played and not twice:  # it is chosen in the game, and the pay follows what was played
        battle = replace(battle, difficulty=played)
    full = won(battle, rules.prices) if result.won else lost(battle, rules.prices, defeated=result.defeated)
    rewards = _share(full, rules.run.pay_percent)
    if twice:
        rewards = [each if each.item else replace(each, amount=2 * each.amount) for each in rewards]
    return battle, rewards


def _record(run: Run, result: Result, rewards: list[Reward], rules: Rules) -> Fought:
    """Keep a battle of a run with what it was fought with, for the achievements."""
    battle = _paid(run, result, rules)[0]
    mine = yours(run.mixing, rules.stock)
    shown = with_boons(battle, run)
    cleared = result.won and run.stage + 1 == len(run.battles)
    return Fought(
        rolled=shown,
        taken=Taken(mine.civ, mine.swaps, field_map.spec(shown).archetype, lost=mine.lost),
        won=result.won,
        played=result.played,
        defeated=result.defeated,
        paid=tuple(rewards),
        report=result.report,
        length=result.length,
        players=result.players,
        run=run.seed,
        cleared=cleared,
        easiest=min(filter(None, (run.easiest, battle.difficulty)), key=DIFFICULTIES.index) if cleared else "",
        played_on=result.difficulty if result.difficulty in DIFFICULTIES else "",
    )


def settle(save: Save, result: Result, rules: Rules) -> tuple[Save, list[Reward]]:
    """Count a result of the run's battle once, and pay it with the feats and achievements that it reaches."""
    run = save.run
    if run is None or not run.mark or result.mark != run.mark:
        return save, []
    after, rewards = _settled(save, result, rules)
    fought = _record(run, result, rewards, rules)
    return kept(replace(after, run_battles=(*after.run_battles, fought))), rewards


def _settled(save: Save, result: Result, rules: Rules) -> tuple[Save, list[Reward]]:
    run = save.run
    if run is None or not run.mark or result.mark != run.mark:
        return save, []
    battle, rewards = _paid(run, result, rules)
    if not result.won:
        paid = paid_into(save, rewards)
        if run.lost >= rules.run.allowed(run.upgrades, "lives"):
            return feats.paid(_ended(paid)), rewards
        spent = ALL_IN_SPENT if run.all_in == run.stage + 1 else run.all_in  # it was fought, so it is not again
        return feats.paid(replace(paid, run=replace(run, lost=run.lost + 1, mark=0, all_in=spent))), rewards
    easiest = min(run.easiest or battle.difficulty, battle.difficulty, key=DIFFICULTIES.index)
    after = replace(run, stage=run.stage + 1, mark=0, easiest=easiest)
    if after.stage == len(run.battles):
        cleared, rewards = _cleared(save, after, Item(run.seed, easiest, battle.potential), rules, rewards)
        return feats.paid(replace(cleared, runs_finished=save.runs_finished + 1)), rewards
    dealt = cards(rules, after)
    after = replace(after, cards=dealt, more=1 if _greedy(after) and dealt else 0)
    return feats.paid(paid_into(replace(save, run=after), rewards)), rewards
