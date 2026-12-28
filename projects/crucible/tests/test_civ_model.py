"""How a data file becomes pieces, what a card says and what may be offered."""

import json
from collections.abc import Mapping
from pathlib import Path

import pytest

from crucible.civs.delivery import Way, of_effect
from crucible.civs.load import BadDataError, Catalogue, effect, load
from crucible.civs.offer import UnprovenError, offered, require_proof
from crucible.civs.words import Words


def write(folder: Path, pieces: list[dict[str, object]]) -> Catalogue:
    tables: dict[str, object] = {
        "groups": {"riders": {"name": "Riders", "things": ["Knight"]}},
        "things": {"Knight": [38], "Stable": [101]},
        "technologies": {"Loom": [22]},
        "without_pieces": [],
    }
    (folder / "civs").mkdir(exist_ok=True)
    for name, value in tables.items():
        _ = (folder / f"{name}.json").write_text(json.dumps(value), encoding="utf-8")
    _ = (folder / "civs" / "a.json").write_text(json.dumps({"civ": "Franks", "pieces": pieces}), encoding="utf-8")
    return load(folder)


def piece(*effects: Mapping[str, object], **more: object) -> dict[str, object]:
    return {"id": "one", "slot": "bonus", "kind": "cavalry", "versions": {"normal": list(effects)}, **more}


def card(folder: Path, *effects: Mapping[str, object]) -> str:
    catalogue = write(folder, [piece(*effects)])
    return Words(catalogue).card(catalogue.piece("franks/one"), "normal")


def test_ages_add_up_and_costs_are_said_once(tmp_path: Path) -> None:
    steps = [
        {"do": "times", "stat": stat, "on": ["@riders"], "value": value, "from_age": age}
        for age, value in (("castle", 0.9), ("imperial", 0.8889))
        for stat in ("food_cost", "gold_cost")
    ]
    assert card(tmp_path, *steps) == "Riders: food and gold cost -10/20% from the Castle/Imperial Age"


def test_numbers_say_their_sign_and_class(tmp_path: Path) -> None:
    said = card(
        tmp_path,
        {"do": "add", "stat": "attack", "class": "archers", "on": ["Knight"], "but": ["Stable"], "value": 2},
        {"do": "give", "stat": "wood", "value": -100},
        {"do": "faster", "stat": "reload_time", "on": ["class:relic"], "value": 1.25},
    )
    assert (
        said
        == "Knight except Stable: attack against archers +2; You start with 100 less wood; Relic: attack 25% faster"
    )


def test_a_field_that_we_do_not_have_is_refused(tmp_path: Path) -> None:
    with pytest.raises(BadDataError):
        _ = effect({"do": "times", "colour": "red"})
    with pytest.raises(BadDataError):
        _ = effect({"do": "times", "from_age": "stone"})
    with pytest.raises(BadDataError):
        _ = write(tmp_path, [piece(slot="hat")])
    with pytest.raises(BadDataError):
        _ = write(tmp_path, [piece(), piece()])
    with pytest.raises(BadDataError):
        _ = write(tmp_path, []).piece("franks/none")


def test_only_a_proven_version_is_offered(tmp_path: Path) -> None:
    proof = {"normal": {"results": "research/experiments/EXP/results.md", "match": "match 1"}}
    catalogue = write(tmp_path, [piece({"do": "no_houses"}, proofs=proof), {**piece(), "id": "two"}])
    assert [(each.key, version) for each, version in offered(catalogue)] == [("franks/one", "normal")]
    require_proof(catalogue.piece("franks/one"), "normal")
    with pytest.raises(UnprovenError):
        require_proof(catalogue.piece("franks/two"), "normal")


@pytest.mark.parametrize(
    ("raw", "way"),
    [
        ({"do": "times"}, Way.SCRIPT),
        ({"do": "times", "from_age": "castle"}, Way.TRIGGER),
        ({"do": "gather_gold", "on": ["@farmers"]}, Way.SCRIPT),
        ({"do": "gather_gold", "on": ["@hunters"]}, Way.UNSURE),
        ({"do": "high_ground_resist", "equal_ground": True}, Way.UNSURE),
        ({"do": "rage"}, Way.UNSURE),
    ],
)
def test_the_way_of_an_effect(raw: Mapping[str, object], way: Way) -> None:
    assert of_effect(effect(raw)).way is way
