"""`python -m crucible.maps FILE.png`: draw maps of all kinds into one picture.

Without more arguments it draws `--count` maps of each kind with dials that the seed rolls. `--kind`, `--players` and
`--dial name=value` choose what is drawn.
"""

import argparse
import random
import sys
import time
from collections.abc import Sequence
from pathlib import Path
from typing import cast

from crucible.maps import preview
from crucible.maps.archetypes import ALL, ARCHETYPES
from crucible.maps.dials import rolled, words
from crucible.maps.land.levels import said
from crucible.maps.make import NoMapError, Spec, make


def shown(spec: Spec) -> preview.Shown:
    """Make one map and write above it what it is."""
    archetype = ALL[spec.archetype]
    before = time.perf_counter()
    field = make(spec)
    seconds = time.perf_counter() - before
    title = f"{archetype.name}, {len(spec.teams)} players, seed {spec.seed}, {seconds:.1f} s"
    return preview.Shown(field, (title, ", ".join(words(archetype.dials, said(spec.dials))) or "Usual"))


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    parser = argparse.ArgumentParser(prog="crucible.maps", description=__doc__)
    _ = parser.add_argument("file", type=Path)
    _ = parser.add_argument("--kind", choices=list(ALL), action="append")
    _ = parser.add_argument("--players", type=int, default=2)
    _ = parser.add_argument("--count", type=int, default=4)
    _ = parser.add_argument("--seed", type=int, default=1)
    _ = parser.add_argument("--dial", action="append", default=[], help="name=value")
    values = cast("dict[str, object]", vars(parser.parse_args(arguments)))
    players, count, first = (cast("int", values[key]) for key in ("players", "count", "seed"))
    chosen = dict(each.split("=", 1) for each in cast("list[str]", values["dial"]))
    maps: list[preview.Shown] = []
    for kind in cast("list[str] | None", values["kind"]) or list(ARCHETYPES):
        dials = ALL[kind].dials
        for seed in range(first, first + count):
            drawn = rolled(dials, random.Random(f"{kind}:{seed}"))
            drawn |= {name: value for name, value in chosen.items() if name in drawn}
            try:
                maps.append(shown(Spec(seed, kind, tuple(range(players)), drawn)))
            except NoMapError as error:
                _ = sys.stderr.write(f"{error}\n")
    if not maps:
        return 1
    preview.sheet(maps, cast("Path", values["file"]), columns=count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
