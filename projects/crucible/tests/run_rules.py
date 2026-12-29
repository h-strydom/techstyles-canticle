"""What a run is made from in the tests: made-up proofs for the unproven data, by name."""

from dataclasses import replace

from melee_battles import LIVE, PRICES

from crucible.civs.load import load
from crucible.give.able import why_not
from crucible.melee import pool
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.mixing import prices as mix_prices
from crucible.run import prices, progress
from crucible.run.rules import Rules

RULES = Rules(LIVE, PRICES, prices.load(), mix_prices.load())


def shipped(rules: Rules) -> Rules:
    """Give the shipped modifiers, as if the made-up enemies had been seen with them."""
    return replace(rules, pool=replace(rules.pool, modifiers=pool.load().modifiers))


def able(rules: Rules) -> Rules:
    """Give only modifiers that the game can be given: the shipped ones, and the made-up Boons that have effects."""
    every = (*rules.pool.modifiers, *shipped(rules).pool.modifiers)
    catalogue = load()
    found = {each.id: each for each in every if not why_not(catalogue, each.effects)}
    return replace(rules, pool=replace(rules.pool, modifiers=tuple(found.values())))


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
