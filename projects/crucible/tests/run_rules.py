"""What a run is made from in the tests: made-up proofs for the unproven data, by name."""

from melee_battles import LIVE, PRICES

from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.mixing import prices as mix_prices
from crucible.run import prices, progress
from crucible.run.rules import Rules

RULES = Rules(LIVE, PRICES, prices.load(), mix_prices.load())


def due(runs: int = 1) -> Save:
    return Save(runs=runs)


def opened(seed: int = 1, rules: Rules = RULES) -> Save:
    return progress.open_run(due(), rules, seed)


def won(save: Save, rules: Rules = RULES) -> Save:
    """Play the next battle and win it, and pick the first card."""
    save = progress.play(save)
    assert save.run
    save, _ = progress.settle(save, Result(save.run.mark, won=True), rules)
    if save.run and save.run.cards:
        save = progress.pick(save, save.run.stage, 0)
    return save
