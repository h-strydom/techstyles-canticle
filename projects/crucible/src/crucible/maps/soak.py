"""`python -m crucible.maps.soak --count 200`: maps of every kind with all dials mixed, to find the refused and slow.

A seed says which map: the kind, 2 to 8 players, their teams and every dial. It prints each map that was refused or
took longer than `SLOW` seconds, and for each kind how many tries the check turned down.
"""

import argparse
import random
import sys
import time
from collections.abc import Sequence
from typing import cast

from crucible.maps.archetypes import LAND
from crucible.maps.dials import rolled
from crucible.maps.fitted import fitted
from crucible.maps.make import NoMapError, Spec, make

SLOW = 1.5


def mixed(seed: int, kind: str) -> Spec:
    """Return the map that a seed stands for: players, teams and dials all differ from seed to seed."""
    rng = random.Random(f"soak:{kind}:{seed}")
    players = rng.randint(2, 8)
    if players > 2 and rng.random() < 0.3:  # noqa: PLR2004 everyone for himself
        teams = tuple(range(players))
    else:
        first = rng.randint(1, players - 1)
        teams = tuple(int(n >= first) for n in range(players))
    return Spec(seed, kind, teams, fitted(kind, rolled(LAND[kind].dials, rng), len(set(teams))))


def _say(line: str) -> None:
    _ = sys.stdout.write(line + "\n")
    _ = sys.stdout.flush()


def _run(kind: str, seeds: range) -> int:
    """Make the maps of one kind. Return how many were refused."""
    refused = 0
    times: list[float] = []
    for seed in seeds:
        spec = mixed(seed, kind)
        dials = " ".join(f"{name}={value}" for name, value in spec.dials.items())
        before = time.perf_counter()
        try:
            _ = make(spec)
        except NoMapError as error:
            refused += 1
            _say(f"REFUSED {kind} seed {seed} teams {spec.teams} {dials}: {error}")
        times.append(time.perf_counter() - before)
        if times[-1] > SLOW:
            _say(f"SLOW {times[-1]:.1f} s {kind} seed {seed} teams {spec.teams} {dials}")
    times.sort()
    slow = sum(each > SLOW for each in times)
    _say(f"{kind}: {len(times)} maps, {refused} refused, {slow} slow, median {times[len(times) // 2]:.2f} s,")
    _say(f"  nine in ten within {times[len(times) * 9 // 10]:.2f} s, longest {times[-1]:.2f} s")
    return refused


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    parser = argparse.ArgumentParser(prog="crucible.maps.soak", description=__doc__)
    _ = parser.add_argument("--kind", choices=list(LAND), action="append")
    _ = parser.add_argument("--count", type=int, default=200)
    _ = parser.add_argument("--first", type=int, default=0)
    values = cast("dict[str, object]", vars(parser.parse_args(arguments)))
    first, count = cast("int", values["first"]), cast("int", values["count"])
    kinds = cast("list[str] | None", values["kind"]) or list(LAND)
    return int(sum(_run(kind, range(first, first + count)) for kind in kinds) > 0)


if __name__ == "__main__":
    sys.exit(main())
