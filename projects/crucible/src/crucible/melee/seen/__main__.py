"""`python -m crucible.melee.seen make|read`: writes the test matches of the Grand Melee, and judges their reports.

`make --out FOLDER` writes the two matches of the first fourteen civilizations, `make --rest` those of all others, and
`make Franks Goths ...` matches of the named ones, filled up to seven. `make --boons` writes the matches that show the
Boons, which take some seconds each, and `make --wild` the one of the wild Boons. `read PLAN RESULT --game VERSION`
judges the report of a match, keeps it under `proofs/` and writes what it showed into the pool.
"""

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from crucible.battle import new_mark
from crucible.bench import result
from crucible.bench.fresh import StaleError
from crucible.bench.judge import PROVEN
from crucible.bench.result import UnreadableError
from crucible.civs.load import Catalogue, load
from crucible.melee import pool as pools
from crucible.melee.pool import Pool
from crucible.melee.seen import scenario
from crucible.melee.seen.plan import (
    COMPUTERS,
    FIRST,
    KINGS_GONE,
    TOWN_CENTERS,
    TOWN_RAZED,
    Plan,
    as_stored,
    boon_plans,
    load_plan,
    plan,
    wild_plan,
)
from crucible.melee.seen.record import Places, TrapError, record

NAME = "canticle-melee"
REPOSITORY = Path(__file__).parents[6]


@dataclass
class _Wanted:
    command: str = ""
    civs: list[str] = field(default_factory=list[str])
    rest: bool = False
    boons: bool = False
    wild: bool = False
    out: Path = Path()
    plan: Path = Path()
    result: Path = Path()
    game: str = ""


def groups(catalogue: Catalogue, civs: Sequence[str], *, rest: bool) -> list[tuple[int, tuple[str, ...]]]:
    """Give the computer players of each match with the number of the match.

    Raises:
        ValueError: there is no such civilization.
    """
    every = sorted({each.civ for each in catalogue.pieces.values()})
    if unknown := [each for each in civs if each not in every]:
        raise ValueError(f"There is no civilization {unknown[0]}.")
    first = [civ for group in FIRST for civ in group]
    wanted = list(civs) or ([each for each in every if each not in first] if rest else first)
    number = len(FIRST) + 1 if rest and not civs else 1
    found: list[tuple[int, tuple[str, ...]]] = []
    for start in range(0, len(wanted), COMPUTERS):
        some = wanted[start : start + COMPUTERS]
        some += [each for each in first if each not in some][: COMPUTERS - len(some)]
        found.append((number + len(found), tuple(some)))
    return found


def _make(wanted: _Wanted) -> None:
    catalogue, pool = load(), pools.load()
    wanted.out.mkdir(parents=True, exist_ok=True)
    if wanted.wild:
        found = wild_plan(catalogue, pool, f"{NAME}-wild", new_mark())
        _write(catalogue, pool, found, wanted.out)
        _say(f"{found.name}: {sum(not each.withheld for each in found.given)} wild Boons")
        return
    if wanted.boons:
        for found in boon_plans(catalogue, pool, new_mark(), wanted.civs):
            _write(catalogue, pool, found, wanted.out)
            _say(f"{found.name}: {sum(not each.withheld for each in found.given)} Boons")
        return
    for number, civs in groups(catalogue, wanted.civs, rest=wanted.rest):
        found = plan(catalogue, pool, civs, f"{NAME}-{number}", new_mark())
        _write(catalogue, pool, found, wanted.out)
        _say(f"{found.name}: {', '.join(civs)}")


def _write(catalogue: Catalogue, pool: Pool, found: Plan, folder: Path) -> None:
    scenario.write(catalogue, pool, found, folder / f"{found.name}.aoe2scenario")
    _ = (folder / f"{found.name}.plan.json").write_text(f"{_text(as_stored(found))}\n", encoding="utf-8")


def _text(value: object) -> str:
    return json.dumps(value, separators=(",", ":"))


def _read(wanted: _Wanted) -> int:
    catalogue = load()
    places = Places(REPOSITORY, pools.FILE, wanted.game)
    try:
        found = load_plan(wanted.plan)
        report, shown = record(catalogue, pools.load(), found, wanted.result, places)
        values = result.read(wanted.result.read_bytes(), found.mark)
    except (StaleError, TrapError, UnreadableError, OSError) as problem:
        _say(f"Nothing was written. {problem}")
        return 1
    for player, verdict in report.play.items():
        _say(f"play of player {player}, {found.civs[player - 1]}: {verdict.what} {verdict.why}".rstrip())
    for given, verdict in report.numbers.items():
        if verdict.what != PROVEN:
            _say(f"player {given.player}, {given.id}: {verdict.what}: {verdict.why}")
    for player in TOWN_RAZED if found.kind == "battle" else ():
        counts = " ".join(
            f"{values.get((found.play_line(player, f'tc{number}'), KINGS_GONE), 0):.0f}" for number in TOWN_CENTERS
        )
        _say(f"player {player}, Town Centers by the ids {TOWN_CENTERS} after a second one was made: {counts}")
    for name, verdict in report.goals.items():
        _say(f"goal {name}: {verdict.what} {verdict.why}".rstrip())
    for part in ("enemy", "goal", "modifier", "seen"):
        _say(f"proofs, {part}: {sum(each.part == part for each in shown)}")
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run one of the commands."""
    parser = argparse.ArgumentParser(prog="crucible.melee.seen", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("make", help="write the scenarios and their plans")
    _ = make.add_argument("civs", nargs="*", help="civilizations, or with --boons the Boons, instead of a whole set")
    _ = make.add_argument("--boons", action="store_true", help="the matches that show the Boons")
    _ = make.add_argument("--wild", action="store_true", help="the one match that shows the wild Boons")
    _ = make.add_argument("--rest", action="store_true", help="all but the first fourteen")
    _ = make.add_argument("--out", type=Path, required=True)
    read = commands.add_parser("read", help="judge a result, and write the proofs")
    _ = read.add_argument("plan", type=Path)
    _ = read.add_argument("result", type=Path, help="the .xsdat file of the match")
    _ = read.add_argument("--game", required=True, help="the version of the game that played it")
    wanted = _Wanted()
    _ = parser.parse_args(arguments, namespace=wanted)
    if wanted.command == "read":
        return _read(wanted)
    try:
        _make(wanted)
    except ValueError as problem:
        parser.error(str(problem))
    return 0


def _say(text: str) -> None:
    _ = sys.stdout.write(text + "\n")


if __name__ == "__main__":
    sys.exit(main())
