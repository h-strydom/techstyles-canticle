"""What the recorder of a test run writes, and the check `tests` reads: a kind and a name on each line."""

import json
from pathlib import Path
from typing import cast

READS = "reads"  # the name of the file, beside the coverage
OPENED, LISTED, STARTED = "opened", "listed", "started"


def read(place: Path) -> dict[str, set[str]]:
    """Give the names of each kind."""
    found: dict[str, set[str]] = {OPENED: set(), LISTED: set(), STARTED: set()}
    for line in place.read_text(encoding="utf-8").splitlines():
        kind, what = cast("list[str]", json.loads(line))
        found[kind].add(what)
    return found
