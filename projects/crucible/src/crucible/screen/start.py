"""Puts the Grand Melee together from what stands on this computer."""

from dataclasses import replace
from pathlib import Path

from crucible.civs import load as civs
from crucible.melee import items, pool, prices
from crucible.mixing.stock import stock, unproven
from crucible.results import results_folder as found_from
from crucible.run import prices as run_prices
from crucible.run.rules import Rules, missing
from crucible.saves.shelf import Shelf
from crucible.screen.board import Cards
from crucible.screen.desk import Desk
from crucible.screen.melee import Melee
from crucible.screen.shown import Rows
from crucible.session import Session

SETTLED = 1.0  # seconds after which the game is surely done with a report


def results_folder() -> Path:
    """Return where the result files of the proofs are, as seen from this file."""
    return found_from(Path(__file__))


def desk(
    profile: Path | None, folder: Path, sample: Path | None = None, version: str = "", settled: float = 0.0
) -> Desk:
    """Open the saves in `folder`. `sample` is a pool file to try the screens with, whatever it claims to have seen.
    `version` is that of the program, which a save is offered to be recalculated for. `settled` is for the session.

    Raises:
        BadDataError: the sample file has no meaning.
    """
    offered = replace(pool.load(sample), test=False) if sample else pool.offered(pool.load(), results_folder())
    # With made-up data, all that the script can give counts as seen.
    mixed = unproven(civs.load()) if sample else stock(civs.load(), results_folder())
    priced = prices.load()

    catalogue = items.load()
    # Made-up data offers the whole list, so that the screens can be looked at.
    shelf = items.all_of(catalogue) if sample else items.offered(catalogue, results_folder())

    rules = Rules(offered, priced, run_prices.load(), mixed, items=shelf)
    runs = not offered.test and not missing(rules)  # without a theme that is whole nothing speaks of runs

    def table(path: Path) -> Melee:  # each with a wait of its own for the game
        return Melee(
            Session(profile, settled),
            offered,
            priced,
            path,
            sample=sample is not None,
            stock=mixed,
            items=shelf,
            runs=runs,
            version=version,
        )

    rows = Rows(Cards(offered, priced), mixed)
    return Desk(Shelf(folder, sample=sample is not None), table, rows, sample=sample is not None, rules=rules)
