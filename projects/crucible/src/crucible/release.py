"""The version of this program. The packed one has no git to ask, so the packing writes it into a file."""

from importlib.resources import files

FILE_NAME = "version.txt"


def packed_name() -> str:
    """Name the version of the packed program."""
    try:
        number = files("crucible").joinpath(FILE_NAME).read_text(encoding="utf-8").strip()
    except OSError:
        number = ""
    return f"{number}-packed" if number else "packed"
