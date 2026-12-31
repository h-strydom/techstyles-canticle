"""`python -m crucible.bench make|read|ally`: writes the matches of the bench, and keeps what was seen in them."""

import argparse
import json
import sys
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
from typing import cast

from crucible.battle import new_mark
from crucible.bench import ally, arrival, castle, castle_judge, fresh, look, result, scenario
from crucible.bench.fresh import StaleError
from crucible.bench.group import CONTROL, Chosen, Match, Refused, choose, matches, together
from crucible.bench.judge import PROVEN
from crucible.bench.measures import ATTRIBUTE, RESOURCE, Key
from crucible.bench.plan import Line, Plan, load_plan, plan, probing, stored
from crucible.bench.record import Places, TrapError, record
from crucible.bench.result import UnreadableError
from crucible.civs.load import DATA, BadDataError, Catalogue, load
from crucible.civs.offer import proof_fault
from crucible.civs.official import PLAYER_RESOURCES
from crucible.give.commands import UndeliverableError
from crucible.give.take import REMOVED
from crucible.melee import items

NAME = "canticle-bench"
ITEMS_NAME = "canticle-items"  # So that a match of the items is not taken for one of the pieces.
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
TRAPS = ("franks/mounted_hp:normal", "armenians/cheap_mule_carts:normal", "bulgarians/stirrups:normal")


# Tried first: the items that needed no new way of giving, those of kinds that do not meet side by side.
ITEMS_FIRST = (
    "medal",
    "bow",
    "jerkin",
    "helm",
    "quiver",
    "stave",
    "compass",
    "saddle",
    "boots",
    "bridle",
    "powder",
    "flask",
    "round",
    "spurs",
)


def _items(catalogue: Catalogue) -> list[str]:
    """Name every rarity of every item, `ITEMS_FIRST` before the others."""
    first = [f"item/{each}" for each in ITEMS_FIRST]
    found = [piece for piece in catalogue.pieces.values() if piece.civ == items.CIV]
    found.sort(key=lambda each: first.index(each.key) if each.key in first else len(first))
    return [f"{each.key}:{version}" for each in found for version in each.versions]


def _byzantine(chosen: list[Chosen]) -> list[Chosen]:
    """Try what heals faster also with the Byzantines, whose team bonus already stands on the same number."""
    heal = Key(RESOURCE, PLAYER_RESOURCES["monk_heal"])
    return [replace(each, civilization="BYZANTINES") for each in chosen if any(m.key == heal for m in each.measures)]


def _item_matches(chosen: list[Chosen], traps: list[Chosen]) -> list[Match]:
    """Group the items: the common ones, then what has a seat with the Byzantines, then the uniques.

    Both seats of such a version stand in the same match, so that one reading says what both showed. The uniques have
    matches of their own, so that what they need cannot spoil the others.
    """
    seated = {(each.key, each.version) for each in chosen if each.civilization == "BYZANTINES"}
    part = {each: 2 if each.version == items.UNIQUE else int((each.key, each.version) in seated) for each in chosen}
    return [match for at in range(3) for match in together([e for e in chosen if part[e] == at], traps)]


def _todo(catalogue: Catalogue) -> list[str]:
    """Name every version, and every taking away, that has no proof that holds."""
    return [
        f"{key}:{version}"
        for key, piece in catalogue.pieces.items()
        if piece.civ != items.CIV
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
    whole: bool = False  # All versions of one key in one match, in the order in which they were asked for.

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
    every = [
        f"{key}:{version}"
        for key, piece in catalogue.pieces.items()
        if piece.civ != items.CIV
        for version in piece.versions
    ]
    chosen: list[Chosen] = []
    refused: list[Refused] = []
    for name in order.wanted or every:
        key, _, version = name.partition(":")
        found = choose(catalogue, key, version or "normal")
        if isinstance(found, Chosen):
            chosen.append(found)
        else:
            refused.append(found)
    if order.whole:
        chosen += _byzantine(chosen)
    out.mkdir(parents=True, exist_ok=True)
    traps = _traps(catalogue) if order.trapped else []
    if order.whole:
        grouped = _item_matches(chosen, traps)
    else:
        grouped = matches(chosen, lambda each: order.rank(catalogue, each), traps)
    for number, match in enumerate(grouped, start=1):
        name = f"{ITEMS_NAME if order.whole else NAME}-{number}"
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


def _groups(catalogue: Catalogue, pieces: list[str]) -> list[tuple[str, ...]]:
    """Put two units with an Elite form into a match, and six without."""
    plain = [key for key in pieces if not castle.unit_of(catalogue, key).research]
    elite = [key for key in pieces if key not in plain]
    return [
        tuple(kind[i : i + size])
        for kind, size in ((elite, castle.PER_MATCH), (plain, castle.PLAIN_PER_MATCH))
        for i in range(0, len(kind), size)
    ]


def _make_castle(catalogue: Catalogue, pieces: list[str], out: Path) -> None:
    """Write the castle matches."""
    fresh.check(catalogue)
    groups = _groups(catalogue, pieces)
    usual = not groups  # Chosen units name their matches, so that no result of the usual ones is written over.
    groups = groups or castle.DEFAULT
    plain = 0
    for number, keys in enumerate(groups, start=1):
        name = f"{NAME}-castle-{number if usual else '-'.join(key.split('/')[1] for key in keys)}"
        if not castle.unit_of(catalogue, keys[0]).research:
            plain += 1
            name = f"{NAME}-castle-plain-{plain}"
        _write_castle(catalogue, castle.plan(catalogue, keys, name, new_mark()), out)


def _write_castle(catalogue: Catalogue, found: castle.CastlePlan, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    scenario.write_castle(catalogue, found, out / f"{found.name}.aoe2scenario")
    _ = (out / f"{found.name}.plan.json").write_text(castle.stored(found), encoding="utf-8")
    players = ", ".join(f"{h.player} {h.civilization} {h.role}" for h in found.holders)
    _say(f"{found.name}: {', '.join(unit.key for unit in found.units)}; {players}")


def _castle_todo(catalogue: Catalogue) -> list[str]:
    """Name the units that a castle match can try and that lack a proof that holds.

    The taking away of a unit without an Elite form is read by the other matches.
    """
    found: list[str] = []
    for key, piece in catalogue.pieces.items():
        try:
            unit = castle.unit_of(catalogue, key)
        except UndeliverableError:
            continue
        versions = ("normal", REMOVED) if unit.research else ("normal",)
        if any(proof_fault(catalogue, piece, version, REPOSITORY) for version in versions):
            found.append(key)
    return found


def _castle(catalogue: Catalogue, found: dict[str, object]) -> int:
    """Run the `castle` command."""
    out = cast("Path", found["out"])
    if found["held"]:
        fresh.check(catalogue)
        _write_castle(catalogue, castle.held_plan(catalogue, f"{NAME}-castle-held", new_mark()), out)
        return 0
    wanted = _castle_todo(catalogue) if found["todo"] else cast("list[str]", found["pieces"])
    _make_castle(catalogue, wanted, out)
    return 0


def _make_arrival(catalogue: Catalogue, key: str, out: Path) -> None:
    fresh.check(catalogue)
    out.mkdir(parents=True, exist_ok=True)
    name = f"{NAME}-arrival-{key.split('/')[1]}"
    found = arrival.write(catalogue, key, out / f"{name}.aoe2scenario", new_mark())
    _ = (out / f"{name}.plan.json").write_text(castle.stored(found), encoding="utf-8")
    _say(f"{name}: a Grand Melee battle in which Britons train {key}")


def _make_look(catalogue: Catalogue, out: Path) -> None:
    fresh.check(catalogue)
    out.mkdir(parents=True, exist_ok=True)
    look.write(catalogue, out / f"{NAME}-look.aoe2scenario")
    _say(f"{NAME}-look: {', '.join(look.LOOKED)}")


def _say_arrival(found: castle.CastlePlan, result_file: Path) -> None:
    """Say what a look into a battle showed. It writes no proof."""
    values = result.read(result_file.read_bytes(), found.mark)
    for each in castle_judge.judge(found, values):
        said = "arrived" if each.what == PROVEN else each.what
        _say(f"{each.subject.key}: {said}{': ' if each.why else ''}{each.why}")


def _plan_of(plan_file: Path) -> Plan | castle.CastlePlan:
    raw = cast("dict[str, object]", json.loads(plan_file.read_text(encoding="utf-8")))
    if raw.get("kind") == castle.KIND:
        return castle.from_stored(cast("castle.Stored", cast("object", raw)))
    return load_plan(plan_file)


def _ally(catalogue: Catalogue, name: str, match: str, saw: str) -> int:
    try:
        ally.write(catalogue, DATA, name if ":" in name else f"{name}:normal", match, saw)
    except (ally.NoTeamPartError, BadDataError, UndeliverableError) as problem:
        _say(f"Nothing was written. {problem}")
        return 1
    _say(f"{name}: written to {DATA / 'allies.json'}; commit it")
    return 0


def _read(catalogue: Catalogue, plan_file: Path, result_file: Path, game: str) -> int:
    try:
        found = _plan_of(plan_file)
        if isinstance(found, castle.CastlePlan) and found.arrival:
            _say_arrival(found, result_file)
            return 0
        verdicts = record(catalogue, found, result_file, game, Places(REPOSITORY))
        if isinstance(found, Plan):
            _say_probes(found, result_file)
    except (StaleError, TrapError, UnreadableError, OSError) as problem:
        _say(f"Nothing was written. {problem}")
        return 1
    for each in verdicts:
        who = f" (player {each.subject.player})" if isinstance(found, castle.CastlePlan) else ""
        _say(f"{each.subject.key}:{each.subject.version}{who}: {each.what}{': ' if each.why else ''}{each.why}")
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
    _ = make.add_argument("--items", action="store_true", help="every rarity of every item instead of pieces")
    _ = make.add_argument("--out", type=Path, required=True)
    units = commands.add_parser("castle", help="write matches that try units with an Elite form")
    _ = units.add_argument(
        "pieces", nargs="*", help="unit pieces, such as goths/huskarl. None: the four that cover all cases"
    )
    _ = units.add_argument("--todo", action="store_true", help="every unit without a holding proof, two in a match")
    _ = units.add_argument("--held", action="store_true", help="one match that tries the units that are not given")
    _ = units.add_argument("--out", type=Path, required=True)
    arrive = commands.add_parser("arrival", help="write a Grand Melee battle that looks whether a borrowed unit came")
    _ = arrive.add_argument("piece", nargs="?", default="franks/throwing_axeman")
    _ = arrive.add_argument("--out", type=Path, required=True)
    looking = commands.add_parser("look", help="write the match in which a person looks at what no script can read")
    _ = looking.add_argument("--out", type=Path, required=True)
    seen = commands.add_parser("ally", help="record that a person saw an ally get his part of a version")
    _ = seen.add_argument("piece", help="key:version, such as berbers/kasbah:normal")
    _ = seen.add_argument("--match", required=True, help="the match that showed it")
    _ = seen.add_argument("--saw", required=True, help="what was seen")
    read = commands.add_parser("read", help="judge a result, and write the proofs")
    _ = read.add_argument("plan", type=Path)
    _ = read.add_argument("result", type=Path, help="the .xsdat file of the match")
    _ = read.add_argument("--game", required=True, help="the version of the game that played it")
    found = cast("dict[str, object]", vars(parser.parse_args(arguments)))
    civilizations = load()  # A castle match tries units of the civilizations, and nothing else.
    catalogue = items.with_items(civilizations, items.load())  # A plan of the other matches may name items.
    if found["command"] == "read":
        return _read(catalogue, cast("Path", found["plan"]), cast("Path", found["result"]), str(found["game"]))
    if found["command"] == "ally":
        return _ally(catalogue, str(found["piece"]), str(found["match"]), str(found["saw"]))
    if found["command"] == "look":
        _make_look(catalogue, cast("Path", found["out"]))
        return 0
    if found["command"] == "arrival":
        _make_arrival(civilizations, str(found["piece"]), cast("Path", found["out"]))
        return 0
    if found["command"] == "castle":
        return _castle(civilizations, found)
    wanted = cast("list[str]", found["pieces"])
    if found["removals"]:
        wanted = [
            f"{key}:{REMOVED}"
            for key, piece in catalogue.pieces.items()
            if piece.slot != "team" and piece.civ != items.CIV
        ]
    if found["items"]:
        wanted = wanted or _items(catalogue)
    if found["todo"]:
        wanted = _todo(catalogue)
    order = _Order(
        wanted,
        frozenset(cast("list[str]", found["first"])),
        frozenset(cast("list[str]", found["expect_wrong"])),
        tuple(_probe(each) for each in cast("list[str]", found["probe"])),
        bool(found["trap"]),
        bool(found["items"]),
    )
    _make(catalogue, order, cast("Path", found["out"]))
    return 0


def _say(text: str) -> None:
    _ = sys.stdout.write(text + "\n")


if __name__ == "__main__":
    sys.exit(main())
