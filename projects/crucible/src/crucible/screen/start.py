"""Puts the Grand Melee together from what stands on this computer."""

from dataclasses import replace
from pathlib import Path

from crucible.civs import load as civs
from crucible.melee import pool, prices
from crucible.mixing.stock import stock, unproven
from crucible.screen.melee import Melee
from crucible.session import Session

SAVE = "save.json"
SAMPLE_SAVE = "sample-save.json"  # what is won with made-up data never reaches the real save


def results_folder() -> Path:
    """Return the top folder of the repository, where the result files of the proofs are.

    The packed file has none, and gets the folder of this file, in which no result is.
    """
    here = Path(__file__)
    return next((each for each in here.parents if (each / "research").is_dir()), here.parent)


def melee(profile: Path | None, folder: Path, sample: Path | None = None) -> Melee:
    """Open the save in `folder`. `sample` is a pool file to try the screens with, whatever it claims to have seen.

    Raises:
        BadDataError: the sample file has no meaning.
    """
    if sample:
        found = replace(pool.load(sample), test=False)
        given = unproven(civs.load())
        return Melee(Session(profile), found, prices.load(), folder / SAMPLE_SAVE, sample=True, stock=given)
    found = pool.offered(pool.load(), results_folder())
    mixed = stock(civs.load(), results_folder())
    return Melee(Session(profile), found, prices.load(), folder / SAVE, stock=mixed)
