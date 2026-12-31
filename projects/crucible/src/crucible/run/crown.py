"""What the Crown upgrades of a run allow. Their levels are all 0 today; the Crown Shop raises them.

Each works on a run that waits, before its first battle is taken into the game, except All In, which names one battle
that is still to come. A run keeps the levels that it was opened with.
"""

import random
from dataclasses import replace

from crucible.melee.curses import chosen
from crucible.melee.model import Rolled
from crucible.melee.save import Save
from crucible.melee.yours import yours
from crucible.run.deal import breaks, deal, fits, keeping_maps, map_of
from crucible.run.model import Run
from crucible.run.picks import boons, offerable_now
from crucible.run.progress import asked, raised
from crucible.run.rules import Rules

_TRIES = 200  # seeds from which the other map of a swap is taken


class UpgradeError(ValueError):
    """No upgrade allows this, or all of it was used."""


def _left(rules: Rules, run: Run, name: str, used: int) -> None:
    if used >= rules.run.allowed(run.upgrades, name):
        raise UpgradeError(f"No upgrade allows one more of {name}.")


def _open(save: Save) -> Run:
    if save.run is None:
        raise ValueError("No run is open.")
    return save.run


def _not_started(run: Run) -> None:
    if run.started:
        raise ValueError("The run has started.")


def swap(save: Save, rules: Rules, place: int) -> Save:
    """Give one battle another map. Enemies, curses, goal and pay stay."""
    run = _open(save)
    _left(rules, run, "swaps", run.swaps)
    _not_started(run)
    old = run.battles[place]
    rng = random.Random(f"{run.seed}:swap:{place}:{run.swaps}")
    rolled = [replace(old, seed=rng.randrange(1, 10**9)) for _ in range(_TRIES)]
    fitting = [each for each in rolled if each.seed != old.seed and fits(rules, each)]
    other = [each for each in fitting if map_of(each) != map_of(old)]
    kept = [each for each in keeping_maps(run.battles, place, other) if not breaks(run.battles, place, map_of(each))[0]]
    if not kept:
        raise UpgradeError("Every other map is in this run twice already.")
    found: Rolled = kept[0]
    battles = tuple(found if n == place else each for n, each in enumerate(run.battles))
    return replace(save, run=replace(run, battles=battles, swaps=run.swaps + 1))


def retheme(save: Save, rules: Rules) -> Save:
    """Roll another theme. Its battles are new, so swapped maps and struck curses are free again.

    Raises:
        NothingToOfferError: no other theme can be played. Nothing is used up.
    """
    run = _open(save)
    _left(rules, run, "retheme", run.rethemes)
    _not_started(run)
    others = replace(rules, themes=tuple(each for each in rules.themes if each.id != run.theme))
    seed = random.Random(f"{run.seed}:retheme").randrange(1, 10**9)
    theme, battles = deal(others, seed)
    battles = tuple(replace(each, difficulty=run.battles[0].difficulty) for each in battles)
    new = replace(run, theme=theme.id, battles=battles, rethemes=run.rethemes + 1, swaps=0, struck=())
    return replace(save, run=new)


def strike(save: Save, rules: Rules, curse: str) -> Save:
    """Take one curse out of the whole run, so that no battle asks for more than the one after it."""
    run = _open(save)
    _left(rules, run, "strikes", len(run.struck))
    _not_started(run)
    if not any(each.id == curse for battle in run.battles for enemy in battle.enemies for each in enemy.curses):
        raise ValueError(f"No enemy of this run has {curse}.")
    battles = tuple(
        replace(
            battle,
            enemies=tuple(
                replace(enemy, curses=tuple(each for each in enemy.curses if each.id != curse))
                for enemy in battle.enemies
            ),
        )
        for battle in run.battles
    )
    return replace(save, run=replace(run, battles=battles, struck=(*run.struck, curse)))


def ban(save: Save, rules: Rules, boon: str) -> Save:
    """Keep one boon out of every pick of this run."""
    run = _open(save)
    _left(rules, run, "bans", len(run.banned))
    _not_started(run)
    if boon in run.banned or boon not in {each.id for each in boons(rules)}:
        raise ValueError(f"{boon} cannot be banned.")
    picks = tuple(each for each in run.picks if each.id != boon)
    return replace(save, run=replace(run, banned=(*run.banned, boon), picks=picks))


def first_boon(save: Save, rules: Rules, boon: str) -> Save:
    """Take one boon of all before the first battle. It can be changed until then."""
    run = _open(save)
    _left(rules, run, "first_boon", 0)
    _not_started(run)
    empty = replace(run, picks=(), upgrades=run.upgrades)
    free = offerable_now(rules, empty, yours(save.mixing, rules.stock))
    found = next((each for each in free if each.id == boon), None)
    if found is None:
        raise ValueError(f"There is no boon {boon} to take.")
    return replace(save, run=replace(run, picks=(chosen(found),)))


def all_in(save: Save, rules: Rules, place: int) -> Save:
    """Put all on one battle that is still to come: it pays double, and is played one difficulty higher."""
    run = _open(save)
    _left(rules, run, "all_in", 0)
    if run.all_in and run.all_in <= run.stage:
        raise ValueError("A run has one battle for All In, and it was played.")
    if run.all_in == run.stage + 1 and run.mark:
        raise ValueError("The battle with All In is being fought.")
    if not run.stage <= place < len(run.battles) or (place == run.stage and run.mark):
        raise ValueError("Only a battle that is still to come can be picked.")
    played = asked(run, run.battles[place].difficulty)  # Greedy already asks a step more
    if raised(played) == played:
        raise ValueError("Nothing is one step higher than this difficulty.")
    return replace(save, run=replace(run, all_in=place + 1))
