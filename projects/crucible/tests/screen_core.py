"""The real core behind a page in a test: one call for each line that comes in, and its answer as one line.

`python screen_core.py POOL [FOLDER]` plays with the made-up data of POOL, and keeps the save in FOLDER, or in a folder
that goes away with it.
"""

import json
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import cast

from crucible import window
from crucible.screen import start


def answer(pool: Path, folder: Path) -> None:
    """Answer until the page hangs up."""
    table = window.Table(start.melee(None, folder, pool))
    for line in sys.stdin:
        asked = cast("dict[str, object]", json.loads(line))
        call = cast("Callable[..., object]", getattr(table, str(asked["call"])))
        _ = sys.stdout.write(json.dumps(call(*cast("list[object]", asked["given"]))) + "\n")
        _ = sys.stdout.flush()


def main() -> int:
    """Run the command."""
    with tempfile.TemporaryDirectory() as folder:
        answer(Path(sys.argv[1]), Path(sys.argv[2] if len(sys.argv) > 2 else folder))
    return 0


if __name__ == "__main__":
    sys.exit(main())
