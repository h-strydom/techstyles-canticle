import json
from collections.abc import Iterator
from pathlib import Path
from typing import cast

import pytest

from scenarios import offered
from scenarios.command import main
from scenarios.records import Document, NotesWouldBeLostError, Record, remake

RECORDS = Path(__file__).parent.parent / "records.json"


def _read(path: Path) -> Document:
    return cast("Document", json.loads(path.read_text("utf-8")))


def _measured(name: str, default: int) -> Record:
    return {"id": f"effect-{name}", "kind": "effect", "name": name, "python": {"default": default}}


def _part(kind: str, name: str) -> Record:
    of_kind = next(each for each in offered.kinds() if each.name == kind)
    return offered.part_of_a_trigger(of_kind, of_kind.ids[name.upper()])


def test_notes_stay_when_the_records_are_made_again(tmp_path: Path) -> None:
    path = tmp_path / "records.json"
    document = remake(path, "library 1", "1.59", [_measured("a", 1), _measured("b", 1)])
    document["makers"] = {"scenarios": 124}
    notes = {"makers": {"used": 5}, "editor": "Two boxes.", "game": "It works.", "findings": ["F-0007"]}
    document["records"][0].update(cast("Record", cast("object", notes)))
    _ = path.write_text(json.dumps(document), "utf-8")

    _ = remake(path, "library 2", "1.60", [_measured("b", 2), _measured("a", 2), _measured("c", 2)])

    after = _read(path)
    b, a, c = after["records"]
    assert a == {**_measured("a", 2), **notes}
    assert b == {**_measured("b", 2), "makers": None, "editor": None, "game": None, "findings": []}
    assert c["name"] == "c"
    assert (after["library"], after["makers"]) == ("library 2", {"scenarios": 124})
    assert after["known"] == {"effect": {"records": 3, "python": 3, "makers": 1, "editor": 1, "game": 1, "findings": 1}}


def test_a_record_with_notes_is_never_dropped(tmp_path: Path) -> None:
    path = tmp_path / "records.json"
    document = remake(path, "library 1", "1.59", [_measured("a", 1), _measured("b", 1)])
    document["records"][0]["editor"] = "Two boxes."
    _ = path.write_text(json.dumps(document), "utf-8")
    before = path.read_bytes()
    with pytest.raises(NotesWouldBeLostError, match="effect-a"):
        _ = remake(path, "library 2", "1.60", [_measured("b", 2)])
    assert path.read_bytes() == before
    assert len(remake(path, "library 2", "1.60", [_measured("a", 2)])["records"]) == 1


def test_what_a_person_added_stays(tmp_path: Path) -> None:
    path = tmp_path / "records.json"
    _ = remake(path, "library 1", "1.59", [_measured("a", 1)])
    document = cast("dict[str, object]", json.loads(path.read_text("utf-8")))
    record = cast("list[dict[str, object]]", document["records"])[0]
    record.update({"editor": False, "findings": False, "question": "Why?"})
    document["note"] = "Mine."
    _ = path.write_text(json.dumps(document), "utf-8")

    known = remake(path, "library 2", "1.60", [_measured("a", 2)])["known"]["effect"]

    after = cast("dict[str, object]", json.loads(path.read_text("utf-8")))
    record = cast("list[dict[str, object]]", after["records"])[0]
    assert (record["editor"], record["findings"], record["question"]) == (False, False, "Why?")
    assert after["note"] == "Mine."
    assert (known["editor"], known["findings"], known["game"]) == (1, 1, 0)


def test_stops_when_a_number_belongs_to_another_name(tmp_path: Path) -> None:
    path = tmp_path / "records.json"
    document = remake(path, "library 1", "1.59", [_measured("a", 1)])
    document["records"][0]["editor"] = False
    _ = path.write_text(json.dumps(document), "utf-8")
    with pytest.raises(NotesWouldBeLostError, match="effect-a is now called b"):
        _ = remake(path, "library 2", "1.60", [{**_measured("a", 2), "name": "b"}])


def test_a_broken_file_is_not_written_over(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(offered, "parts_of_triggers", lambda: iter(()))
    path = tmp_path / "records.json"
    _ = path.write_text("{", "utf-8")
    assert main(["records", str(path)]) == 2
    assert path.read_text("utf-8") == "{"
    assert "records.json" in capsys.readouterr().err


def test_a_value_that_our_example_gives_is_no_default() -> None:
    python = {record["id"]: record["python"] for record in offered.settings()}
    ours = ("unit-x", "unit-unit-const", "unit-name", "unit-reference-id", "trigger-name", "player-player-id", "tile-x")
    for name in ours:
        assert python[name]["default"] is None
        assert python[name]["given"] == "when it is made"
    assert python["unit-rotation"] == {"type": "int", "default": 0}


def test_measures_what_the_library_writes_by_itself() -> None:
    python = _part("effect", "enable_disable_technology")["python"]
    assert python["arguments"] == ["source_player", "technology", "enabled"]
    fields = cast("list[dict[str, object]]", python["fields"])
    written = {field["name"]: field["written_when_left_out"] for field in fields}
    assert written == {"source_player": 1, "technology": 16, "enabled": 1, "item_id": 16}
    assert {field["file_type"] for field in fields} == {"s32"}
    assert python["also_written"] == {"quantity_float": "NaN"}


def test_says_what_the_library_cannot_do(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    assert _part("effect", "create_object_attack")["python"]["problem"] == "unreadable without arguments"
    assert _part("condition", "or")["python"]["problem"] == "no function in the library"
    assert not list(tmp_path.iterdir()), "The library left a copy of the unreadable file."


def test_the_command_measures_and_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def only_timers() -> Iterator[Record]:
        yield _part("condition", "timer")

    monkeypatch.setattr(offered, "parts_of_triggers", only_timers)  # All of them take half a minute.
    path = tmp_path / "records.json"
    assert main(["records", str(path)]) == 0
    records = {record["id"]: record for record in _read(path)["records"]}
    assert records["condition-10"]["name"] == "timer"
    assert records["map-map-size"]["python"]["type"] == "int"
    assert "condition: records 1, python 1" in capsys.readouterr().out


def test_the_stored_records_belong_to_the_installed_library() -> None:
    stored = _read(RECORDS)
    assert stored["library"] == offered.LIBRARY, "Run: uv run scenarios records tools/scenarios/records.json"
    ids = [record["id"] for record in stored["records"]]
    assert len(ids) == len(set(ids))
    members = {f"{kind.name}-{member.value}" for kind in offered.kinds() for member in kind.ids}
    assert members <= set(ids)
