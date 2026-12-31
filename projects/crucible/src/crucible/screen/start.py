"""Puts the Grand Melee together from what stands on this computer."""

from dataclasses import replace
from pathlib import Path

from crucible import packed_proofs
from crucible.civs import load as civs
from crucible.melee import pool, prices
from crucible.mixing.stock import stock, unproven
from crucible.saves.shelf import Shelf
from crucible.screen.board import Cards
from crucible.screen.desk import Desk
from crucible.screen.melee import Melee
from crucible.screen.shown import Rows
from crucible.session import Session


def results_folder() -> Path:
    """Return the top folder of the repository, where the result files of the proofs are.

    The packed program has none. It gets the list that its packing wrote, and without one a folder with no result.
    """
    here = Path(__file__)
    if (listed := here.parents[1] / packed_proofs.FILE_NAME).is_file():
        return listed
    return next((each for each in here.parents if (each / "research").is_dir()), here.parent)


def desk(profile: Path | None, folder: Path, sample: Path | None = None) -> Desk:
    """Open the saves in `folder`. `sample` is a pool file to try the screens with, whatever it claims to have seen.

    Raises:
        BadDataError: the sample file has no meaning.
    """
    offered = replace(pool.load(sample), test=False) if sample else pool.offered(pool.load(), results_folder())
    # With made-up data, all that the script can give counts as seen.
    mixed = unproven(civs.load()) if sample else stock(civs.load(), results_folder())
    priced = prices.load()

    def table(path: Path) -> Melee:  # each with a wait of its own for the game
        return Melee(Session(profile), offered, priced, path, sample=sample is not None, stock=mixed)

    rows = Rows(Cards(offered, priced), mixed)
    return Desk(Shelf(folder, sample=sample is not None), table, rows, sample=sample is not None)
