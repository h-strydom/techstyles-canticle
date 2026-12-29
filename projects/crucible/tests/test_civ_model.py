"""How a data file becomes pieces, what a card says and what may be offered."""

import json
from collections.abc import Mapping
from pathlib import Path

import pytest

from crucible.civs.delivery import Way, of_effect
from crucible.civs.load import BadDataError, Catalogue, effect, load
from crucible.civs.offer import UnprovenError, digest, offered, require_proof
from crucible.civs.words import Words
from crucible.give.sent import sent


def write(folder: Path, pieces: list[dict[str, object]]) -> Catalogue:
    tables: dict[str, object] = {
        "groups": {"riders": {"name": "Riders", "things": ["Knight"]}},
        "things": {"Knight": [38], "Stable": [101]},
        "technologies": {"Loom": [22]},
        "rare": {},
    }
    (folder / "civs").mkdir(exist_ok=True)
    for name, value in tables.items():
        _ = (folder / f"{name}.json").write_text(json.dumps(value), encoding="utf-8")
    _ = (folder / "civs" / "a.json").write_text(json.dumps({"civ": "Franks", "pieces": pieces}), encoding="utf-8")
    return load(folder)


def piece(*effects: Mapping[str, object], **more: object) -> dict[str, object]:
    return {"id": "one", "slot": "bonus", "versions": {"normal": list(effects)}, **more}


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


def proven(folder: Path, match: str = "match 1", results: str = "results.md", value: float = 1.2) -> Catalogue:
    effects = (effect({"do": "times", "stat": "speed", "on": ["Knight"], "value": 1.2}),)
    now = sent(write(folder, []), effects)
    _ = (folder / "game.json").write_text('{"version": "101.1"}', encoding="utf-8")
    shown = {"effects": digest(effects), "delivered": now.delivered, "targets": now.targets, "game": "101.1"}
    proof = {"normal": {"results": results, "match": match, **shown}}
    speed = {"do": "times", "stat": "speed", "on": ["Knight"], "value": value}
    return write(folder, [piece(speed, proofs=proof), {**piece(speed), "id": "two"}])


def test_only_a_proven_version_is_offered(tmp_path: Path) -> None:
    _ = (tmp_path / "results.md").write_text("In match 1 it was seen.", encoding="utf-8")
    catalogue = proven(tmp_path)
    assert [(each.key, version) for each, version in offered(catalogue, tmp_path)] == [("franks/one", "normal")]
    require_proof(catalogue, catalogue.piece("franks/one"), "normal", tmp_path)
    with pytest.raises(UnprovenError):
        require_proof(catalogue, catalogue.piece("franks/two"), "normal", tmp_path)


@pytest.mark.parametrize(
    "proof",
    [{"results": "none.md"}, {"match": "match 2"}, {"value": 1.5}],
    ids=["no such file", "a match that the file does not name", "a changed number"],
)
def test_a_proof_that_does_not_hold_offers_nothing(tmp_path: Path, proof: dict[str, str]) -> None:
    _ = (tmp_path / "results.md").write_text("In match 1 it was seen.", encoding="utf-8")
    catalogue = proven(tmp_path, **proof)  # pyright: ignore[reportArgumentType] one field at a time
    assert offered(catalogue, tmp_path) == []
    with pytest.raises(UnprovenError):
        require_proof(catalogue, catalogue.piece("franks/one"), "normal", tmp_path)


def test_an_empty_match_is_refused(tmp_path: Path) -> None:
    with pytest.raises(BadDataError):
        _ = proven(tmp_path, match="")


@pytest.mark.parametrize(
    ("raw", "way"),
    [
        ({"do": "times"}, Way.SCRIPT),
        ({"do": "times", "from_age": "castle"}, Way.TRIGGER),
        ({"do": "gather_gold", "on": ["@farmers"]}, Way.SCRIPT),
        ({"do": "gather_gold", "on": ["@hunters"]}, Way.UNSURE),
        ({"do": "high_ground_resist", "equal_ground": True}, Way.UNSURE),
        ({"do": "rage"}, Way.UNSURE),
        ({"do": "also_gathers", "on": ["Forager"], "resources": ["wood"]}, Way.SCRIPT),
        ({"do": "also_gathers", "on": ["Forager", "@hunters"], "resources": ["wood"]}, Way.UNSURE),
        ({"do": "strong_together", "stat": "hit_points"}, Way.UNSURE),
    ],
)
def test_the_way_of_an_effect(raw: Mapping[str, object], way: Way) -> None:
    assert of_effect(effect(raw)).way is way


def test_a_proposal_of_the_owner_is_never_offered(tmp_path: Path) -> None:
    _ = (tmp_path / "results.md").write_text("In match 1 it was seen.", encoding="utf-8")
    _ = proven(tmp_path)
    [path] = (tmp_path / "civs").glob("*.json")
    text = path.read_text(encoding="utf-8").replace('"pieces"', '"proposed": true, "pieces"', 1)
    _ = path.write_text(text, encoding="utf-8")
    catalogue = load(tmp_path)
    assert offered(catalogue, tmp_path) == []
    with pytest.raises(UnprovenError, match="proposal"):
        require_proof(catalogue, catalogue.piece("franks/one"), "normal", tmp_path)
