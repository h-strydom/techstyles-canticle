"""Items at the bench: a match tries their rarities, and a proof of each rarity offers the item."""

import json
import shutil
from dataclasses import replace
from pathlib import Path

import pytest
from bench_matches import content

from crucible.bench.__main__ import main
from crucible.bench.expected import COSTS, applied
from crucible.bench.group import Chosen, choose, matches, together
from crucible.bench.judge import PROVEN, judge
from crucible.bench.measures import ATTRIBUTE, TECH_COST, Key, Measure, measures
from crucible.bench.plan import Line, Plan, load_plan, plan
from crucible.bench.record import Places, record, unbacked
from crucible.bench.result import read
from crucible.civs.load import DATA, Catalogue, load
from crucible.civs.official import ATTRIBUTES
from crucible.give.take import effects_of
from crucible.melee import items

LISTED = items.load()
_NAMES = {number: name for name, number in ATTRIBUTES.items()}


def price(catalogue: Catalogue, key: Key) -> float:
    """Give what the game reads for a price before anything is given: -1 where there is none."""
    kind, names = ("things", catalogue.things) if key.kind == ATTRIBUTE else ("technologies", catalogue.technologies)
    costing = set(catalogue.costs[kind][("food", "wood", "stone", "gold")[resource(key)]])
    return 100.0 if any(key.number in numbers for name, numbers in names.items() if name in costing) else -1.0


def resource(key: Key) -> int:
    """Give the game's number of the resource that a price is in."""
    if key.kind == ATTRIBUTE:
        return {"food_cost": 0, "wood_cost": 1, "stone_cost": 2, "gold_cost": 3}[_NAMES[key.attribute]]
    return key.attribute


def priced(key: Key) -> bool:
    return key.kind == TECH_COST or (key.kind == ATTRIBUTE and key.attribute in COSTS)


def lacking(catalogue: Catalogue, key: Key) -> bool:
    return key.kind == ATTRIBUTE and key.number in catalogue.lacks.get(f"{key.attribute}:{key.damage_class}", [])


def played(catalogue: Catalogue, made: Plan, mark: int) -> bytes:
    """Make up a match in which every number follows from what was given, on the real prices of the game."""
    given: dict[int, dict[Key, list[Measure]]] = {}
    for subject in made.subjects:
        for effect in effects_of(catalogue.piece(subject.key), subject.version):
            for each in measures(catalogue, effect):
                given.setdefault(subject.player, {}).setdefault(each.key, []).append(each)
    bases: dict[Key, float] = {}

    def base(key: Key) -> float:
        if lacking(catalogue, key):
            return -1.0
        return price(catalogue, key) if priced(key) else 100.0

    def reading(line: Line, stage: int) -> float:
        if line.key not in bases:
            bases[line.key] = base(line.key)
        found, start = given.get(line.player, {}).get(line.key, []), bases[line.key]
        return applied(line.key, start, found, stage - 1) if stage and start >= 0 else start

    return content(made, reading, mark)


# A common one, and two uniques whose commands set a number.
@pytest.mark.parametrize("name", ["stave", "cradle", "patient"])
def test_an_item_that_the_bench_has_proven_in_every_rarity_is_offered(tmp_path: Path, name: str) -> None:
    catalogue = items.with_items(load(), LISTED)
    versions = items.by_name(LISTED)[name].versions
    chosen = [choose(catalogue, f"item/{name}", rarity) for rarity in versions]
    found = [each for each in chosen if isinstance(each, Chosen)]
    assert len(found) == len(chosen)
    data = tmp_path / "data"
    _ = shutil.copytree(DATA, data, ignore=shutil.ignore_patterns("proofs"))
    for number, match in enumerate(matches(found), start=1):
        made = plan(catalogue, match, f"match-{number}", number)
        result = tmp_path / f"{number}.xsdat"
        _ = result.write_bytes(played(catalogue, made, number))
        verdicts = record(catalogue, made, result, catalogue.game, Places(tmp_path, data))
        assert {each.what for each in verdicts} == {PROVEN}
    proven = items.load(proofs=data / "proofs" / "item.json")
    assert unbacked(items.with_items(load(), proven), tmp_path) == []
    item = items.by_name(proven)[name]
    assert items.offered(replace(proven, items=(item,)), tmp_path) == (item,)
    short = replace(item, proofs={key: each for key, each in item.proofs.items() if key != versions[-1]})
    assert items.offered(replace(proven, items=(short,)), tmp_path) == ()


def test_every_item_that_the_script_gives_can_be_tried() -> None:
    catalogue = items.with_items(load(), LISTED)
    refused = [
        f"{key}:{version}"
        for key, piece in catalogue.pieces.items()
        if piece.civ == items.CIV
        for version in piece.versions
        if not isinstance(choose(catalogue, key, version), Chosen)
    ]
    assert refused == []


def test_the_proofs_in_the_data_are_of_items_that_there_are() -> None:
    proofs = DATA / "proofs" / "item.json"
    known = {f"item/{each.id}" for each in LISTED.items}
    assert set(json.loads(proofs.read_text()) if proofs.is_file() else {}) <= known


def test_every_item_proof_in_the_data_is_borne_out_by_its_record() -> None:
    assert unbacked(items.with_items(load(), LISTED), Path(__file__).parents[3]) == []


def test_with_real_prices_a_match_can_prove_every_rarity_of_every_item() -> None:
    catalogue = items.with_items(load(), LISTED)
    versions = [
        (key, each) for key, piece in catalogue.pieces.items() if piece.civ == items.CIV for each in piece.versions
    ]
    chosen = [found for key, version in versions if isinstance(found := choose(catalogue, key, version), Chosen)]
    unproven: list[str] = []
    for number, match in enumerate(together(chosen), start=1):
        made = plan(catalogue, match, f"match-{number}", number)
        values = read(played(catalogue, made, number), number)
        unproven += [
            f"{each.subject.key}:{each.subject.version} {each.why[:60]}"
            for each in judge(catalogue, made, values)
            if each.what != PROVEN
        ]
    assert unproven == []


@pytest.mark.parametrize("seats", [("BRITONS", "BYZANTINES"), ("BYZANTINES", "BRITONS")])
def test_no_proof_is_written_when_one_seat_of_a_version_reads_wrong(tmp_path: Path, seats: tuple[str, str]) -> None:
    catalogue = items.with_items(load(), LISTED)
    found = choose(catalogue, "item/book", "epic")
    assert isinstance(found, Chosen)
    data = tmp_path / "data"
    _ = shutil.copytree(DATA, data, ignore=shutil.ignore_patterns("proofs"))
    (match,) = together([replace(found, civilization=each) for each in seats])
    made = plan(catalogue, match, "match-1", 1)
    # Only the first seat is played as given. The other reads what its control reads.
    result = tmp_path / "1.xsdat"
    _ = result.write_bytes(played(catalogue, replace(made, subjects=made.subjects[:1]), 1))
    verdicts = record(catalogue, made, result, catalogue.game, Places(tmp_path, data))
    assert {each.what for each in verdicts} == {PROVEN, "wrong"}
    assert not items.by_name(items.load(proofs=data / "proofs" / "item.json"))["book"].proofs


def test_a_version_with_a_byzantine_seat_is_tried_with_both_seats_in_one_match(tmp_path: Path) -> None:
    assert (
        main(["make", "--items", "item/book:epic", "item/book:rare", "item/beads:legendary", "--out", str(tmp_path)])
        == 0
    )
    seats: dict[tuple[str, str], set[str]] = {}
    for path in tmp_path.glob("*.plan.json"):
        made = load_plan(path)
        civilizations = dict(made.civilizations)
        for each in made.subjects:
            seats.setdefault((each.key, each.version), set()).add(f"{path.name}:{civilizations[each.player]}")
    for name in (("item/book", "epic"), ("item/beads", "legendary")):
        assert {seat.split(":")[1] for seat in seats[name]} == {"BRITONS", "BYZANTINES"}
        assert len({seat.split(":")[0] for seat in seats[name]}) == 1
