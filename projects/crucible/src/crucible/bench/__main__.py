"""`python -m crucible.bench make|read`: writes the matches of the bench, and reads what the game wrote."""

import argparse
import sys
from collections import Counter
from pathlib import Path
from typing import cast

from crucible.battle import new_mark
from crucible.bench import result, scenario
from crucible.bench.group import CONTROL, Chosen, Refused, choose, matches
from crucible.bench.measures import ATTRIBUTE, Key
from crucible.bench.plan import Line, Plan, load_plan, plan, probing, stored
from crucible.bench.record import Places, StaleError, record
from crucible.bench.result import UnreadableError
from crucible.civs.load import Catalogue, load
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


def _make(catalogue: Catalogue, wanted: list[str], twisted: frozenset[str], out: Path, probes: tuple[Key, ...]) -> None:
    every = [f"{key}:{version}" for key, piece in catalogue.pieces.items() for version in piece.versions]
    chosen: list[Chosen] = []
    refused: list[Refused] = []
    for name in wanted or every:
        key, _, version = name.partition(":")
        found = choose(catalogue, key, version or "normal")
        if isinstance(found, Chosen):
            chosen.append(found)
        else:
            refused.append(found)
    out.mkdir(parents=True, exist_ok=True)
    grouped = matches(chosen)
    for number, match in enumerate(grouped, start=1):
        name = f"{NAME}-{number}"
        found_plan = plan(catalogue, match, name, new_mark(), twisted)
        if number == 1 and probes:
            found_plan = probing(found_plan, probes)
        scenario.write(catalogue, found_plan, out / f"{name}.aoe2scenario")
        _ = (out / f"{name}.plan.json").write_text(stored(found_plan), encoding="utf-8")
        kind = "watching" if match.watched else "reading"
        _say(f"{name}: {kind}, {len(found_plan.subjects)} versions, {len(found_plan.lines)} lines")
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
    except (StaleError, UnreadableError, OSError) as problem:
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
    _ = make.add_argument("--out", type=Path, required=True)
    read = commands.add_parser("read", help="judge a result, and write the proofs")
    _ = read.add_argument("plan", type=Path)
    _ = read.add_argument("result", type=Path, help="the .xsdat file of the match")
    _ = read.add_argument("--game", required=True, help="the version of the game that played it")
    found = cast("dict[str, object]", vars(parser.parse_args(arguments)))
    catalogue = load()
    if found["command"] == "read":
        return _read(catalogue, cast("Path", found["plan"]), cast("Path", found["result"]), str(found["game"]))
    twisted = frozenset(cast("list[str]", found["expect_wrong"]))
    probes = tuple(_probe(each) for each in cast("list[str]", found["probe"]))
    wanted = cast("list[str]", found["pieces"])
    if found["removals"]:
        wanted = [f"{key}:{REMOVED}" for key, piece in catalogue.pieces.items() if piece.slot != "team"]
    _make(catalogue, wanted, twisted, cast("Path", found["out"]), probes)
    return 0


def _say(text: str) -> None:
    _ = sys.stdout.write(text + "\n")


if __name__ == "__main__":
    sys.exit(main())
