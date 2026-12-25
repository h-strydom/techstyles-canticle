"""Tests of our own in a match: a map, scripts, and what they record."""

import hashlib
import json
import struct
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest
from game_table import Table, commit
from invented_game import Course, head, start_record, state_record

from matches import state
from matches.batch import BatchStoppedError
from matches.command import main
from matches.match import WrongMatchError
from matches.plan import PlanError, read
from matches.script import map_text, mark_of, script_text

type MakeBatch = Callable[..., Path]
type MakeTable = Callable[..., Table]
FOLDER = "research/experiments/EXP-20260101-01-test"
ROOM, RULE = f"{FOLDER}/room.rms", "tools/rooms/rule.xs"
OWN = {ROOM: "<PLAYER_SETUP>\n", RULE: "rule test active { }\n"}
START = start_record((1, 13), -1, 900)


def record(second: int, name: bytes, *values: bytes) -> bytes:
    return head(1006, second, 1) + struct.pack("<i", len(name)) + name + b"".join(values) + struct.pack("<i", 0)


FULL = record(
    3,
    b"fight",
    struct.pack("<2i", 1, -7),
    struct.pack("<if", 2, 0.5),
    struct.pack("<2i", 3, 3) + "h\u00e9".encode(),
    struct.pack("<i3f", 4, 1.5, 2.5, 0),
    struct.pack("<2i2f", 5, 2, 0.25, 8),
)


def test_a_map_and_scripts_of_ours_are_played_and_hashed(table: MakeTable):
    one = table(Course(), own=OWN, map=ROOM, scripts=[RULE])
    assert one.run()
    installed = one.game.files["resources/_common/random-map-scripts/canticle-match.rms"]
    assert installed == b"#includeXS canticle-match.xs\n<PLAYER_SETUP>\n"
    script = one.game.files["resources/_common/xs/canticle-match.xs"].decode()
    assert "const int cLimit = 900;" in script
    assert script.endswith("\nrule test active { }\n")
    (line,) = one.lines
    assert line["own_files"] == {path: hashlib.sha256(text.encode()).hexdigest() for path, text in OWN.items()}


def test_the_mark_of_the_match_follows_the_map_and_the_scripts():
    one = [mark_of(script_text(900, map_text("Arabia"), b"int a;"))]
    others = [
        mark_of(script_text(900, map_text("Arena"), b"int a;")),
        mark_of(script_text(900, map_text("Arabia"), b"int b;")),
        mark_of(script_text(901, map_text("Arabia"), b"int a;")),
    ]
    assert len({*one, *others}) == 4
    assert one == [mark_of(script_text(900, map_text("Arabia"), b"int a;"))]
    assert all(0 < mark < 10**9 for mark in (*one, *others)), "A number in a script has at most 9 digits."


def test_a_match_with_another_script_stops_the_batch(table: MakeTable):
    one = table(Course(), own=OWN, map=ROOM, scripts=[RULE])
    one.game.other_mark = 1
    with pytest.raises(WrongMatchError, match="map or script"):
        _ = one.run()
    assert one.lines[0]["ended"] == "wrong settings"


def test_an_empty_map_of_ours_is_not_replaced_by_one_of_the_game():
    assert map_text("a/b.rms", b"") == b"#includeXS canticle-match.xs\n"


def test_a_batch_on_a_map_of_the_game_names_no_files(table: MakeTable):
    one = table(Course())
    assert one.run()
    assert "own_files" not in one.lines[0]


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"map": f"{FOLDER}/other.rms"}, "other.rms"),
        ({"map": "../room.rms"}, "name of a map"),
        ({"scripts": ["../rule.xs"]}, "path of a script"),
        ({"scripts": [7]}, "path of a script"),
        ({"scripts": RULE}, "must be a list"),
    ],
)
def test_a_wrong_name_of_a_file_is_refused(make_batch: MakeBatch, changes: dict[str, object], message: str):
    with pytest.raises(PlanError, match=message):
        _ = read(make_batch(own=OWN, **changes))


@pytest.mark.parametrize(
    "text",
    ["#includeXS other.xs\n", "#include_drs Arabia.rms\n", "#INCLUDE other.rms\n", "  # include_drs other.rms 54\n"],
)
def test_a_map_brings_no_other_file_past_the_plan(make_batch: MakeBatch, text: str):
    with pytest.raises(PlanError, match=r"room\.rms includes"):
        _ = read(make_batch(own={ROOM: "<PLAYER_SETUP>\n" + text}, map=ROOM))


@pytest.mark.parametrize(
    "text", ['include "other.xs";\n', "int a = 1; include/**/'other.xs';\n", 'Include\n"other.xs";']
)
def test_a_script_brings_no_other_file_past_the_plan(make_batch: MakeBatch, text: str):
    with pytest.raises(PlanError, match=r"rule\.xs includes"):
        _ = read(make_batch(own={RULE: text}, scripts=[RULE]))


def test_a_script_that_changed_after_the_batch_is_refused(make_batch: MakeBatch):
    path = make_batch(own=OWN, map=ROOM, scripts=[RULE])
    file = path.parents[3] / RULE
    _ = file.write_text("rule other active { }\n")
    with pytest.raises(PlanError, match=r"rule\.xs changed after"):
        _ = read(path)
    commit(path.parents[3])
    with pytest.raises(PlanError, match=r"rule\.xs changed after"):
        _ = read(path)


def test_the_records_of_a_test_are_read():
    found = state.read(START + state_record(0, 1) + FULL + record(4, b"end"))
    assert found.records == (
        state.Record(3, 3000, "fight", (-7, 0.5, "h\u00e9", (1.5, 2.5, 0.0), (0.25, 8.0))),
        state.Record(4, 4000, "end", ()),
    )
    assert list(found.seconds) == [0]


def test_half_a_record_is_left_out():
    for size in range(1, len(FULL)):
        found = state.read(START + FULL[:size])
        assert (found.records, found.cut) == ((), True)


def test_an_unknown_value_in_a_record_is_refused():
    with pytest.raises(state.StateError, match="value of kind 9"):
        _ = state.read(START + record(1, b"fight", struct.pack("<2i", 9, 1)))


def test_the_command_prints_the_records(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    file = tmp_path / "state.xsdat"
    _ = file.write_bytes(START + FULL + record(4, b"end"))
    assert main(["records", str(file)]) == 0
    first, second = capsys.readouterr().out.splitlines()
    assert json.loads(first) == {
        "second": 3,
        "milliseconds": 3000,
        "name": "fight",
        "values": [-7, 0.5, "h\u00e9", [1.5, 2.5, 0.0], [0.25, 8.0]],
    }
    assert json.loads(second)["name"] == "end"


def test_a_script_with_a_mistake_stops_the_batch(table: MakeTable):
    """The game then runs the match without any script, behind a message. A restart does not help."""
    one = table(Course(silent=True, ends=5000), own=OWN, map=ROOM, scripts=[RULE])
    one.game.on_wait = lambda: setattr(
        one.game, "screen", "a message" if one.game.screen == "match" else one.game.screen
    )
    with pytest.raises(state.StateError, match="mistake"):
        _ = one.run()
    (line,) = one.lines
    assert (line["ended"], one.game.starts) == ("unreadable", 0)
    assert list(cast("dict[str, str]", line["files"])) == ["batch-001-message.png"]
    assert "/" not in str(line["notes"]), "The line is public, and names no place on this computer."


def test_a_match_that_never_began_is_no_mistake_of_a_script(table: MakeTable):
    one = table(Course(silent=True, stands_still=0, shows="menu"), Course(), own=OWN, map=ROOM, scripts=[RULE])
    assert one.run()
    assert [line["ended"] for line in one.lines] == ["left", "win"]


def test_a_match_that_stands_still_at_its_start_is_a_hang(table: MakeTable):
    one = table(Course(silent=True, stands_still=0), Course(), own=OWN, map=ROOM, scripts=[RULE])
    assert one.run()
    assert [line["ended"] for line in one.lines] == ["hang", "win"]
    assert one.game.starts == 1


def test_the_last_file_is_read_again_when_it_is_torn(table: MakeTable):
    one = table(Course(restarts=True), own=OWN, map=ROOM, scripts=[RULE], state_each_second=False)
    get, looks = one.game.get, [0]

    def torn(path: str) -> bytes | None:
        content = get(path)
        if content and path.endswith(".xsdat") and one.game.screen == "statistics":
            looks[0] += 1
            return content[:40] if looks[0] < 3 else content
        return content

    one.game.get = torn
    assert one.run()
    assert one.lines[0]["ended"] == "win"


def test_a_cut_file_and_odd_numbers_are_said(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    file = tmp_path / "state.xsdat"
    odd = record(1, b"odd", *[struct.pack("<if", 2, float(value)) for value in ("nan", "inf")])
    odd += record(2, b"place", struct.pack("<i3f", 4, float("nan"), 1, 2))
    _ = file.write_bytes(START + odd + FULL[:-1])
    assert main(["records", str(file)]) == 0
    printed = capsys.readouterr()
    lines = [cast("dict[str, object]", json.loads(line)) for line in printed.out.splitlines()]
    assert [line["values"] for line in lines] == [[None, None], [[None, 1.0, 2.0]]]
    assert "NaN" not in printed.out
    assert "cut" in printed.err


def test_a_test_may_keep_no_record_of_each_second(table: MakeTable):
    """Its script begins the file again and again. A look in between finds an empty file, or half of one."""
    one = table(Course(restarts=True), own=OWN, map=ROOM, scripts=[RULE], state_each_second=False)
    get, looks = one.game.get, [0]

    def torn(path: str) -> bytes | None:
        looks[0] += 1
        content = get(path)
        return content[: looks[0] % 90] if content and one.game.screen == "match" and looks[0] % 3 else content

    one.game.get = torn
    assert one.run()
    (line,) = one.lines
    assert (line["result"], line["seconds"], line["notes"]) == (1, 200, [])
    assert cast("dict[str, object]", line["settings"])["state_each_second"] is False


def test_a_test_that_loses_seconds_without_saying_so_gets_a_note(table: MakeTable):
    one = table(Course(restarts=True), own=OWN, map=ROOM, scripts=[RULE])
    assert one.run()
    assert "misses" in str(one.lines[0]["notes"])
    assert "state_each_second" not in cast("dict[str, object]", one.lines[0]["settings"])


@pytest.mark.parametrize(
    ("changes", "message"),
    [({"state_each_second": 0}, "true or false"), ({"state_each_second": False}, "only a script of a test")],
)
def test_only_a_test_can_do_without_the_seconds(make_batch: MakeBatch, changes: dict[str, object], message: str):
    with pytest.raises(PlanError, match=message):
        _ = read(make_batch(**changes))


def test_each_line_says_how_many_orders_the_computer_players_gave(table: MakeTable):
    one = table(Course(computer_orders=7), own=OWN, map=ROOM, scripts=[RULE])
    assert one.run()
    assert (one.lines[0]["computer_orders"], one.lines[0]["ended"]) == (7, "win")


def test_a_match_with_too_many_orders_of_the_computer_players_ends_the_experiment(table: MakeTable):
    """Playing until a match is quiet would choose the matches by what happened in them."""
    one = table(
        Course(computer_orders=3), Course(), own=OWN, map=ROOM, scripts=[RULE], matches=2, most_computer_orders=2
    )
    for _ in range(2):  # also when somebody starts it again
        with pytest.raises(BatchStoppedError, match="orders"):
            _ = one.run()
    assert [(line["ended"], line["result"]) for line in one.lines] == [("computer orders", "void")]


def test_the_other_batches_of_the_experiment_stop_too(table: MakeTable):
    one = table(Course(computer_orders=1), Course(), own=OWN, map=ROOM, scripts=[RULE], most_computer_orders=0)
    with pytest.raises(BatchStoppedError):
        _ = one.run()
    other = one.path.with_name("other.json")
    _ = other.write_bytes(one.path.read_bytes())
    commit(other.parent)
    one.path = other
    with pytest.raises(BatchStoppedError, match="orders"):
        _ = one.run()
    assert len(one.lines) == 1


def test_as_many_orders_as_the_limit_are_allowed(table: MakeTable):
    one = table(Course(computer_orders=2), own=OWN, map=ROOM, scripts=[RULE], most_computer_orders=2)
    assert one.run()
    assert one.lines[0]["ended"] == "win"


def test_orders_are_counted_when_the_file_of_the_script_is_cut(table: MakeTable):
    one = table(Course(computer_orders=1, file_ends=100), own=OWN, map=ROOM, scripts=[RULE], most_computer_orders=0)
    with pytest.raises(BatchStoppedError, match="orders"):
        _ = one.run()


def test_half_a_recording_does_not_show_that_there_were_no_orders(table: MakeTable):
    one = table(Course(recording_ends=100), Course(), own=OWN, map=ROOM, scripts=[RULE], most_computer_orders=0)
    assert one.run()
    assert [line["ended"] for line in one.lines] == ["incomplete", "win"]


def test_without_a_limit_half_a_recording_is_only_noted(table: MakeTable):
    one = table(Course(recording_ends=100, page_winner=1), own=OWN, map=ROOM, scripts=[RULE])
    assert one.run()
    assert (one.lines[0]["ended"], "no end" in str(one.lines[0]["notes"])) == ("win", True)


def test_a_limit_for_these_orders_needs_a_recording(table: MakeTable):
    one = table(Course(), Course(), own=OWN, map=ROOM, scripts=[RULE], most_computer_orders=0)
    names = one.game.names

    def without_the_first(folder: str) -> list[str]:
        found = names(folder)
        return found if one.lines else [name for name in found if not name.endswith(".aoe2record")]

    one.game.names = without_the_first
    assert one.run()
    assert [line["ended"] for line in one.lines] == ["incomplete", "win"]
    assert "computer_orders" not in one.lines[0]
