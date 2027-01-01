"""Where the result files of the proofs are."""

from pathlib import Path

LIST = "packed_proofs.json"  # what the packing found in them, in the folder of the package


def results_folder(of: Path | None = None) -> Path:
    """Return the top folder of the repository that holds this file.

    The packed program has none. It gets the list that its packing wrote, and without one a folder with no result.
    """
    of = of or Path(__file__)
    listed = (each / LIST for each in of.parents if each.name == "crucible" and (each / LIST).is_file())
    return next(listed, None) or next((each for each in of.parents if (each / "research").is_dir()), of.parent)
