"""`python -m crucible.bench make|read`: writes the matches of the bench, and reads what the game wrote."""

import argparse
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from crucible.battle import new_mark
from crucible.bench import fresh, result, scenario
from crucible.bench.fresh import StaleError
from crucible.bench.group import CONTROL, Chosen, Refused, choose, matches
from crucible.bench.measures import ATTRIBUTE, Key
from crucible.bench.plan import Line, Plan, load_plan, plan, probing, stored
from crucible.bench.record import Places, TrapError, record
from crucible.bench.result import UnreadableError
from crucible.civs.load import Catalogue, load
from crucible.civs.offer import proof_fault
from crucible.give.take import REMOVED

NAME = "canticle-bench"
REPOSITORY = Path(__file__).parents[5]


def _probe(text: str) -> Key:
    number, attribute, damage_class = (int(each) for each in text.split(":"))
    return Key(ATTRIBUTE, number, attribute, damage_class)


def _say_probes(found: Plan, file: Path) -> None:
    values = result.read(file.read_bytes(), found.mark)
    for key in found.probes:
        value = values.get((found.lines.index(Line(CONTROL, key)), 0), "no reading")
        _say(f"probe: unit {key.number}, attribute {key.attribute}, class {key.damage_class}: {value}")


# Versions that loaded and measured as expected in a first match, so that a trap that says no shows a working match.
TRAPS = ("franks/mounted_hp:normal", "armenians/warrior_priest:normal", "bulgarians/free_militia:normal")


def _todo(catalogue: Catalogue) -> list[str]:
    """Name every version, and every taking away, that has no proof that holds."""
    return [
        f"{key}:{version}"
        for key, piece in catalogue.pieces.items()
        for version in (*piece.versions, *((REMOVED,) if piece.slot != "team" else ()))
        if proof_fault(catalogue, piece, version, REPOSITORY)
    ]


@dataclass(frozen=True)
class _Order:
    """What to make, and what of it matters most."""

    wanted: list[str]
    first: frozenset[str] = frozenset()
    twisted: frozenset[str] = frozenset()
    probes: tuple[Key, ...] = ()
    trapped: bool = False

    def rank(self, catalogue: Catalogue, each: Chosen) -> int:
        """Give 0 to what was asked for first, then what can be offered, then what waits for the owner."""
        if f"{each.key}:{each.version}" in self.first:
            return 0
        return 2 if catalogue.piece(each.key).proposed else 1


def _traps(catalogue: Catalogue) -> list[Chosen]:
    found = (choose(catalogue, *name.split(":")) for name in TRAPS)
    return [each for each in found if isinstance(each, Chosen)]


def _make(catalogue: Catalogue, order: _Order, out: Path) -> None:
    fresh.check(catalogue)  # Before anybody plays a match that could not be read.
    every = [f"{key}:{version}" for key, piece in catalogue.pieces.items() for version in piece.versions]
    chosen: list[Chosen] = []
    refused: list[Refused] = []
    for name in order.wanted or every:
        key, _, version = name.partition(":")
        found = choose(catalogue, key, version or "normal")
        if isinstance(found, Chosen):
            chosen.append(found)
        else:
            refused.append(found)
    out.mkdir(parents=True, exist_ok=True)
    traps = _traps(catalogue) if order.trapped else []
    grouped = matches(chosen, lambda each: order.rank(catalogue, each), traps)
    for number, match in enumerate(grouped, start=1):
        name = f"{NAME}-{number}"
        found_plan = plan(catalogue, match, name, new_mark(), order.twisted)
        if number == 1 and order.probes:
            found_plan = probing(found_plan, order.probes)
        scenario.write(catalogue, found_plan, out / f"{name}.aoe2scenario")
        _ = (out / f"{name}.plan.json").write_text(stored(found_plan), encoding="utf-8")
        kind = "watching" if match.watched else "reading"
        pieces = len({each.key for each in found_plan.subjects if not each.trap})
        civs = len({civ for _, civ in match.civilizations})
        said = f"{len(found_plan.subjects)} versions of {pieces} pieces, {civs} civilizations"
        _say(f"{name}: {kind}, {said}, {len(found_plan.lines)} lines")
    said = "".join(f"{each.key}:{each.version}: {each.why}\n" for each in refused)
    _ = (out / "not-measurable.txt").write_text(said, encoding="utf-8")
    _say(f"{len(grouped)} matches for {len(chosen)} versions; {len(refused)} not measurable")
    for why, count in Counter(each.why for each in refused).most_common(12):
        _say(f"  {count}: {why}")


def _read(catalogue: Catalogue, plan_file: Path, result_file: Path, game: str) -> int:
    try:
        found = load_plan(plan_file)
        verdicts = record(catalogue, found, result_file, game, Places(REPOSITORY))
        _say_probes(found, result_file)
    except (StaleError, TrapError, UnreadableError, OSError) as problem:
        _say(f"Nothing was written. {problem}")
        return 1
    for each in verdicts:
        _say(f"{each.subject.key}:{each.subject.version}: {each.what}{': ' if each.why else ''}{each.why}")
    _say(", ".join(f"{what} {count}" for what, count in Counter(v.what for v in verdicts).most_common()))
    return 0


def main(arguments: list[str] | None = None) -> int:
    """Run one of the commands."""
    parser = argparse.ArgumentParser(prog="crucible.bench", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("make", help="write the scenarios and their plans")
    _ = make.add_argument("pieces", nargs="*", help="key:version, such as britons/shepherds:normal. None: all")
    _ = make.add_argument("--expect-wrong", action="append", default=[], help="key:version to expect wrongly")
    _ = make.add_argument("--probe", action="append", default=[], help="unit:attribute:class, read in match 1")
    _ = make.add_argument("--removals", action="store_true", help="take each piece from its own civilization instead")
    _ = make.add_argument("--todo", action="store_true", help="every version and taking away without a holding proof")
    _ = make.add_argument("--first", action="append", default=[], help="key:version to put into the first match")
    _ = make.add_argument("--trap", action="store_true", help="add to each match two traps that have to come out wrong")
    _ = make.add_argument("--out", type=Path, required=True)
    read = commands.add_parser("read", help="judge a result, and write the proofs")
    _ = read.add_argument("plan", type=Path)
    _ = read.add_argument("result", type=Path, help="the .xsdat file of the match")
    _ = read.add_argument("--game", required=True, help="the version of the game that played it")
    found = cast("dict[str, object]", vars(parser.parse_args(arguments)))
    catalogue = load()
    if found["command"] == "read":
        return _read(catalogue, cast("Path", found["plan"]), cast("Path", found["result"]), str(found["game"]))
    wanted = cast("list[str]", found["pieces"])
    if found["removals"]:
        wanted = [f"{key}:{REMOVED}" for key, piece in catalogue.pieces.items() if piece.slot != "team"]
    if found["todo"]:
        wanted = _todo(catalogue)
    order = _Order(
        wanted,
        frozenset(cast("list[str]", found["first"])),
        frozenset(cast("list[str]", found["expect_wrong"])),
        tuple(_probe(each) for each in cast("list[str]", found["probe"])),
        bool(found["trap"]),
    )
    _make(catalogue, order, cast("Path", found["out"]))
    return 0


def _say(text: str) -> None:
    _ = sys.stdout.write(text + "\n")


if __name__ == "__main__":
    sys.exit(main())
