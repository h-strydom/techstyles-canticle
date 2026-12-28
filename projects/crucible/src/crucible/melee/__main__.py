"""`python -m crucible.melee POOL`: roll many battles from a pool file and print what they pay."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import cast

from crucible.melee import pool, prices, table


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    parser = argparse.ArgumentParser(prog="crucible.melee", description=__doc__)
    _ = parser.add_argument("pool", type=Path, help="a pool file, test data too")
    _ = parser.add_argument("--count", type=int, default=1000)
    _ = parser.add_argument("--potential", type=int, default=0)
    _ = parser.add_argument("--seed", type=int, default=1)
    values = cast("dict[str, object]", vars(parser.parse_args(arguments)))
    loaded = pool.load(Path(str(values["pool"])))
    count, potential, seed = (int(str(values[key])) for key in ("count", "potential", "seed"))
    if loaded.test:
        _ = sys.stdout.write("TEST DATA: nothing of this pool was seen in the game, and no player is offered it.\n")
    for line in table.table(table.lines(loaded, prices.load(), count, potential, seed)):
        _ = sys.stdout.write(line + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
