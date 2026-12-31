"""What a run is made from in the tests: made-up proofs for the unproven data, by name.

Every civilization of a theme stands in as an enemy that was seen with every modifier and goal. The modifiers are the
shipped ones that the game can be given, and the made-up Boons that have effects.
"""

from dataclasses import replace

from melee_battles import LIVE, PRICES

from crucible.civs.load import load
from crucible.give.able import why_not
from crucible.melee import items, pool
from crucible.melee.pool import Aim, Opponent, Pool
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.run import prices, progress, themes
from crucible.run.rules import Rules

_CATALOGUE = load()
_EVERY = {each.id: each for each in (*LIVE.modifiers, *pool.load().modifiers)}
MODIFIERS = tuple(each for each in _EVERY.values() if not why_not(_CATALOGUE, each.effects))
CIVS = sorted({civ for theme in themes.load() for civ in theme.civs})


def opponent(civ: str) -> Opponent:
    return Opponent(civ, seen=dict.fromkeys([*(each.id for each in MODIFIERS), "king", "raze"]))


SEEN = Pool(tuple(map(opponent, CIVS)), MODIFIERS, goals=(Aim("king"), Aim("raze")))


def _unbuilt(*_: object) -> None:
    """Take every battle as made. Making the maps of thousands of runs takes hours; `test_run_made` makes real ones."""


RULES = Rules(SEEN, PRICES, prices.load(), build=_unbuilt, items=items.all_of(items.load()))


def due(runs: int = 1) -> Save:
    return Save(runs=runs)


def opened(seed: int = 1, rules: Rules = RULES) -> Save:
    return progress.open_run(due(), rules, seed)


def won(save: Save, rules: Rules = RULES) -> Save:
    """Play the next battle and win it, and pick the first card."""
    save = progress.play(save, rules)
    assert save.run
    save, _ = progress.settle(save, Result(save.run.mark, won=True), rules)
    while save.run and save.run.cards:  # Greedy and Trade-In give more than one pick
        save = progress.pick(save, save.run.stage, 0, rules)
    return save


def only(*names: str) -> Rules:
    """Give the rules with these themes only."""
    return replace(RULES, themes=tuple(each for each in RULES.themes if each.id in names))
