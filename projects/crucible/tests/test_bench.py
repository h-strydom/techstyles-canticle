import json
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from bench_matches import GAME, content, given, planned, repository

from crucible.bench.fresh import StaleError
from crucible.bench.judge import NOT_MEASURABLE, PROVEN, WRONG, judge
from crucible.bench.plan import Line, Plan
from crucible.bench.record import Places, record, unbacked
from crucible.bench.result import UnreadableError, read
from crucible.civs.load import Catalogue, load
from crucible.civs.offer import offered

SHEPHERDS = "britons/shepherds:normal"  # Work rate times 1.25.
TOWN_CENTERS = "britons/cheap_town_centers:normal"  # Half the wood, from the Castle Age.


def _json(path: Path) -> dict[str, object]:
    return cast("dict[str, object]", json.loads(path.read_text(encoding="utf-8")))


def _said(catalogue: Catalogue, found: Plan, data: bytes) -> str:
    (verdict,) = judge(catalogue, found, read(data, found.mark))
    return verdict.what


def _record(tmp_path: Path, found: Plan, data: bytes, game: str = GAME) -> tuple[Path, Path]:
    root, folder = repository(tmp_path / "repository")
    result = tmp_path / "result.xsdat"
    _ = result.write_bytes(data)
    _ = record(load(folder), found, result, game, Places(root, folder))
    return root, folder


def _offered(root: Path, folder: Path) -> list[str]:
    return [f"{piece.key}:{version}" for piece, version in offered(load(folder), root)]


def test_a_match_that_shows_the_effect_proves_the_version(tmp_path: Path) -> None:
    found = planned(load(), SHEPHERDS)
    root, folder = _record(tmp_path, found, content(found, given(lambda rate: rate * 1.25)))

    assert _offered(root, folder) == [SHEPHERDS]
    assert unbacked(load(folder), root) == []
    entry = _json(folder / "proofs" / "britons.json")["britons/shepherds"]
    said = cast("dict[str, dict[str, str]]", entry)["normal"]
    assert said["game"] == GAME
    assert said["date"]


def test_a_wrong_value_gives_no_proof(tmp_path: Path) -> None:
    found = planned(load(), SHEPHERDS)
    data = content(found, given(lambda rate: rate * 1.1))

    assert _said(load(), found, data) == WRONG
    root, folder = _record(tmp_path, found, data)
    assert _offered(root, folder) == []


def test_a_missing_line_is_never_a_pass() -> None:
    found = planned(load(), SHEPHERDS)
    right = given(lambda rate: rate * 1.25)

    def without_one(line: Line, stage: int) -> float | None:
        return None if (line, stage) == (found.lines[1], 4) else right(line, stage)

    assert _said(load(), found, content(found, without_one)) == NOT_MEASURABLE


@pytest.mark.parametrize("kept", [0.3, 0.6, 0.95])
def test_a_match_cut_short_is_never_a_pass(kept: float) -> None:
    found = planned(load(), SHEPHERDS)
    data = content(found, given(lambda rate: rate * 1.25))

    assert _said(load(), found, data[: int(len(data) * kept)]) == NOT_MEASURABLE


def test_the_file_of_another_match_is_refused() -> None:
    found = planned(load(), SHEPHERDS)
    with pytest.raises(UnreadableError):
        _ = read(content(found, given(lambda rate: rate), mark=7), found.mark)


def test_an_old_game_version_writes_nothing(tmp_path: Path) -> None:
    found = planned(load(), SHEPHERDS)
    data = content(found, given(lambda rate: rate * 1.25))

    with pytest.raises(StaleError):
        _ = _record(tmp_path, found, data, game="101.102.1")
    assert not (tmp_path / "repository" / "projects").exists()


def test_a_piece_changed_after_its_proof_is_not_offered(tmp_path: Path) -> None:
    found = planned(load(), SHEPHERDS)
    root, folder = _record(tmp_path, found, content(found, given(lambda rate: rate * 1.25)))
    civ = folder / "civs" / "britons.json"
    _ = civ.write_text(civ.read_text(encoding="utf-8").replace('"value": 1.25', '"value": 1.3', 1), encoding="utf-8")

    assert _offered(root, folder) == []


def test_a_piece_changed_between_the_match_and_its_reading_is_not_proven() -> None:
    found = planned(load(), SHEPHERDS)
    stale = replace(found, subjects=tuple(replace(each, effects="0" * 16) for each in found.subjects))

    assert _said(load(), stale, content(found, given(lambda rate: rate * 1.25))) == NOT_MEASURABLE


@pytest.mark.parametrize("factor", [1.25, 1.0])
def test_a_version_expected_wrongly_on_purpose_is_never_proven(tmp_path: Path, factor: float) -> None:
    found = planned(load(), SHEPHERDS, twisted=True)
    data = content(found, given(lambda rate: rate * factor))

    assert _said(load(), found, data) == WRONG
    root, folder = _record(tmp_path, found, data)
    assert _offered(root, folder) == []


def test_an_effect_has_to_wait_for_its_age() -> None:
    found = planned(load(), TOWN_CENTERS)
    in_time = content(found, given(lambda wood: float(int(wood / 2 + 0.5)), base=275.0, from_stage=3))
    early = content(found, given(lambda wood: float(int(wood / 2 + 0.5)), base=275.0, from_stage=1))

    assert _said(load(), found, in_time) == PROVEN
    assert _said(load(), found, early) == WRONG


def test_a_number_that_cannot_change_proves_nothing() -> None:
    found = planned(load(), SHEPHERDS)

    assert _said(load(), found, content(found, given(lambda rate: rate, base=0.0))) == NOT_MEASURABLE


def test_a_proof_written_by_hand_is_found(tmp_path: Path) -> None:
    found = planned(load(), SHEPHERDS)
    root, folder = _record(tmp_path, found, content(found, given(lambda rate: rate * 1.25)))
    (kept,) = (root / "projects" / "crucible" / "proofs").glob("*.json")
    text = _json(kept)
    values = cast("list[list[float]]", text["values"])
    text["values"] = [[line, stage, 1.0] for line, stage, _ in values]
    _ = kept.write_text(json.dumps(text), encoding="utf-8")

    assert unbacked(load(folder), root) == ["britons/shepherds normal"]


def test_every_proof_in_the_data_is_borne_out_by_its_record() -> None:
    assert unbacked(load(), Path(__file__).parents[3]) == []
