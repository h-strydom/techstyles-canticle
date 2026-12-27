"""Whole batches with an invented game: who won, and what happens when something goes wrong."""

import contextlib
import hashlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import cast

import fastjsonschema
import pytest
from game_table import PLAN, Table, commit
from invented_game import BLACK, SEED, Course

from matches.batch import BatchStoppedError
from matches.lobby import UnknownScreenError
from matches.match import PauseError, WrongMatchError
from matches.plan import PlanError
from matches.store import StoreError

type MakeTable = Callable[..., Table]


def notes(table: Table, number: int = 0) -> str:
    return " ".join(cast("list[str]", table.lines[number]["notes"]))


@pytest.mark.parametrize("winner", [1, 2])
def test_the_winner_is_found_although_the_other_one_led(table: MakeTable, winner: int):
    one = table(Course(winner=winner))
    assert one.run()
    (line,) = one.lines
    assert (line["result"], line["ended"], line["seconds"], line["seed"]) == (winner, "win", 200, SEED)
    assert line["sources"] == {"script": winner, "recording": winner, "page": winner}
    assert line["notes"] == []


@pytest.mark.parametrize("place", [493, 514, 528, 700])
def test_the_crown_is_found_wherever_the_length_of_the_names_puts_it(table: MakeTable, place: int):
    one = table(Course(winner=2))
    one.game.crown_at = place
    assert one.run()
    assert one.lines[0]["sources"] == {"script": 2, "recording": 2, "page": 2}


def test_the_line_names_the_stored_files_and_the_settings(table: MakeTable):
    one = table(Course())
    _ = one.run()
    (line,) = one.lines
    files = cast("dict[str, str]", line["files"])
    folder = one.store.folder / "EXP-20260101-01-test/batch-001"
    assert {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in folder.iterdir()} == files
    assert {name.removeprefix("batch-001-") for name in files} == {
        *("state.xsdat", "match.aoe2record", "end.png", "statistics.png")
    }
    assert line["players"] == [{"name": "AI", "version": "101.0.1"}, {"name": "AI (CD version)", "version": "101.0.1"}]
    settings = cast("dict[str, object]", line["settings"])
    assert settings["civilizations"] == "Britons, Celts"
    assert settings["runner"] == "a" * 40


def test_a_batch_plays_all_its_matches(table: MakeTable):
    one = table(Course(winner=1), Course(winner=2), matches=2)
    assert one.run()
    assert [line["result"] for line in one.lines] == [1, 2]
    assert one.run()  # There is nothing left to do.
    assert len(one.lines) == 2


def test_the_time_limit_is_not_a_win(table: MakeTable):
    one = table(Course(ends=500, winner=2), time_limit=120)
    assert one.run()
    (line,) = one.lines
    assert (line["result"], line["ended"], line["seconds"]) == ("draw", "time limit", 120)
    assert line["sources"] == {}


@pytest.mark.parametrize("wrong", [Course(recorded_winner=2), Course(page_winner=2)])
def test_a_match_does_not_count_when_the_sources_disagree(table: MakeTable, wrong: Course):
    one = table(wrong, Course(winner=2))
    assert one.run()
    assert [line["result"] for line in one.lines] == ["void", 2]
    assert one.lines[0]["ended"] == "sources disagree"
    assert "different winners" in notes(one)


def test_the_page_is_enough_without_a_resignation(table: MakeTable):
    one = table(Course(winner=2, recorded_winner=None))
    assert one.run()
    assert one.lines[0]["result"] == 2
    assert one.lines[0]["sources"] == {"script": 2, "recording": None, "page": 2}


@pytest.mark.parametrize("screen", [None, BLACK, "no window"])
def test_after_a_hang_the_game_is_restarted_and_the_match_is_void(table: MakeTable, screen: str | None):
    one = table(Course(stands_still=50, shows=screen), Course(winner=2))
    assert one.run()
    assert [(line["result"], line["ended"]) for line in one.lines] == [("void", "hang"), (2, "win")]
    assert one.lines[0]["seconds"] == 49
    assert one.game.starts == 1


def test_a_game_without_a_window_is_noticed_at_once(table: MakeTable):
    one = table(Course(ends=800, stands_still=300, shows="no window"), Course())
    assert one.run()
    assert "no window" in notes(one)
    assert one.game.seconds() < 150


def test_a_match_whose_file_stops_before_its_end_is_void_and_stored(table: MakeTable):
    one = table(Course(ends=300, file_ends=250), Course(winner=2))
    assert one.run()
    first, second = one.lines
    assert (first["result"], first["ended"], first["seconds"]) == ("void", "incomplete", 249)
    assert first["sources"] == {"script": None, "recording": 1, "page": 1}
    assert "batch-001-match.aoe2record" in cast("dict[str, str]", first["files"])
    assert second["result"] == 2
    assert one.game.starts == 0


def test_short_calls_do_not_hide_a_hang(table: MakeTable):
    one = table(Course(stands_still=300, ends=800), Course())
    calls = 0
    while not one.lines:
        one.stop_at, calls = one.game.seconds() + 50, calls + 1
        with contextlib.suppress(PauseError):
            _ = one.run()
        assert calls < 10
    assert one.lines[0]["ended"] == "hang"


def test_the_third_hang_stops_the_batch(table: MakeTable):
    one = table(*[Course(stands_still=50)] * 3)
    with pytest.raises(BatchStoppedError, match="restarted 2 times"):
        _ = one.run()
    assert one.game.starts == 2
    assert len(one.lines) == 3
    with pytest.raises(BatchStoppedError, match="3 matches"):
        _ = one.run()


def test_a_freeze_is_waited_out_and_noted(table: MakeTable):
    one = table(Course(freezes=60))
    assert one.run()
    assert one.lines[0]["result"] == 1
    assert "stood still for about 40 s" in notes(one)


def test_an_unknown_screen_stops_the_batch_with_a_picture(table: MakeTable):
    one = table(Course(stands_still=50, shows="something new"))
    with pytest.raises(UnknownScreenError, match=r"unknown-001\.png"):
        _ = one.run()
    assert (one.store.pictures() / "unknown-001.png").is_file()
    assert one.lines == []
    assert one.game.clicks[-1] == "start"


def test_nothing_is_clicked_on_an_unknown_screen_before_the_match(table: MakeTable):
    one = table(Course())
    one.game.screen = "single-player"
    one.game.on_wait = lambda: setattr(one.game, "screen", "an offer from the shop")
    with pytest.raises(UnknownScreenError):
        _ = one.run()
    assert one.game.clicks == []


def test_a_match_that_somebody_left_is_void(table: MakeTable):
    one = table(Course(stands_still=50, shows="menu"), Course())
    assert one.run()
    assert [line["ended"] for line in one.lines] == ["left", "win"]
    assert one.game.starts == 0


def test_a_stopped_runner_goes_on_with_the_same_match(table: MakeTable):
    one = table(Course(winner=2), Course(winner=1), matches=2)
    one.stop_at = 40
    with pytest.raises(PauseError):
        _ = one.run()
    assert one.lines == []
    one.game.wait(100)  # The match ends while nobody looks.
    one.stop_at = None
    assert one.run()
    assert [line["result"] for line in one.lines] == [2, 1]


def test_the_time_can_be_over_between_two_matches(table: MakeTable):
    one = table(Course())
    one.stop_at = -1
    assert not one.run()
    assert one.game.clicks == []


def test_a_note_about_a_match_that_never_began_is_forgotten(table: MakeTable):
    one = table(Course(), Course())
    one.stop_at = 40
    with pytest.raises(PauseError):
        _ = one.run()
    one.stop_at = None
    one.game.start()
    one.game.remove("profile/canticle-match.xsdat")
    assert one.run()
    assert [line["result"] for line in one.lines] == [1]


def test_a_match_of_another_batch_is_not_touched(table: MakeTable):
    one = table(Course())
    one.stop_at = 40
    with pytest.raises(PauseError):
        _ = one.run()
    other = one.path.with_name("other.json")
    _ = other.write_bytes(one.path.read_bytes())
    commit(one.path.parent)
    one.path = other
    with pytest.raises(StoreError, match=r"batch\.json"):
        _ = one.run()


def test_a_match_of_another_experiment_is_not_touched(table: MakeTable):
    one = table(Course())
    one.stop_at = 40
    with pytest.raises(PauseError):
        _ = one.run()
    folder = one.path.parent.with_name("EXP-20260101-02-other")
    folder.mkdir()
    _ = (folder / "plan.md").write_text(PLAN.replace("0101-01", "0101-02"), encoding="utf-8", newline="\n")
    _ = (folder / one.path.name).write_bytes(one.path.read_bytes())
    commit(folder)
    one.path = folder / one.path.name
    with pytest.raises(StoreError, match="EXP-20260101-01-test"):
        _ = one.run()


SCHEMA = Path(__file__).parents[3] / "standards/templates/match.schema.json"


@pytest.mark.parametrize(
    "course",
    [
        Course(),
        Course(ends=2000),
        Course(page_winner=2),
        Course(stands_still=50),
        Course(stands_still=50, shows="menu"),
        Course(file_ends=100),
        Course(computer_orders=5),
    ],
)
def test_every_kind_of_line_follows_the_schema(table: MakeTable, course: Course):
    one = table(course, Course(), most_computer_orders=4)
    with contextlib.suppress(BatchStoppedError):  # after too many orders of the computer players
        assert one.run()
    assert one.lines
    check = fastjsonschema.compile(cast("dict[str, object]", json.loads(SCHEMA.read_text(encoding="utf-8"))))
    for line in one.lines:
        _ = cast("object", check(line))


def test_a_batch_that_changed_after_its_first_match_is_refused(table: MakeTable):
    one = table(Course(), Course())
    assert one.run()
    _ = one.path.write_text(one.path.read_text().replace("900", "901"))
    commit(one.path.parent)
    with pytest.raises(StoreError, match="RUN-3"):
        _ = one.run()


def test_a_game_that_is_off_is_started(table: MakeTable):
    one = table(Course())
    one.game.off = True
    assert one.run()
    assert one.game.starts == 1


def test_a_game_that_starts_black_is_started_again(table: MakeTable):
    one = table(Course())
    one.game.off = True
    one.game.starts_as = [BLACK]
    assert one.run()
    assert one.game.starts == 2
    assert [line["result"] for line in one.lines] == [1]


@pytest.mark.parametrize("screen", [BLACK, "no window"])
def test_a_game_that_never_starts_stops_the_batch(table: MakeTable, screen: str):
    one = table(Course())
    one.game.off = True
    one.game.starts_as = [screen] * 5
    with pytest.raises(BatchStoppedError, match="restarted 2 times"):
        _ = one.run()
    assert one.game.starts == 3


def test_a_start_that_ends_on_an_unknown_screen_stops_the_batch(table: MakeTable):
    one = table(Course())
    one.game.off = True
    one.game.starts_as = ["news"]
    with pytest.raises(UnknownScreenError, match="does not come to its menu"):
        _ = one.run()


def test_a_lost_press_of_the_speed_key_is_repeated(table: MakeTable):
    one = table(Course(ends=800))
    begin = one.game.begin

    def start_with_a_lost_press() -> None:
        begin()
        one.game.refuses_presses = 1

    one.game.begin = start_with_a_lost_press
    assert one.run()
    assert one.said[1:3] == ["  speed 4.0", "  speed 8.0"]
    assert one.lines[0]["notes"] == []


def test_a_runner_stopped_between_the_speed_keys_does_not_press_them_all_again(table: MakeTable):
    one = table(Course(ends=800), speed=4)
    press = one.game.key

    def press_and_stop(name: str) -> None:
        one.game.key = press
        press(name)
        raise KeyboardInterrupt

    one.game.key = press_and_stop
    with pytest.raises(KeyboardInterrupt):
        _ = one.run()
    assert one.run()
    assert [text for text in one.said if "speed" in text] == ["  speed 4.0"]
    assert one.lines[0]["notes"] == []


def test_a_match_that_runs_too_fast_is_slowed_down(table: MakeTable):
    one = table(Course(ends=800), speed=4)
    begin = one.game.begin

    def start_faster() -> None:
        begin()
        one.game.key("j")

    one.game.begin = start_faster
    assert one.run()
    assert [text for text in one.said if "speed" in text] == ["  speed 8.0", "  speed 4.0"]
    assert one.lines[0]["notes"] == []


def test_another_speed_than_planned_is_noted(table: MakeTable):
    one = table(Course(ends=800))
    begin = one.game.begin

    def start_without_keys() -> None:
        begin()
        one.game.refuses_presses = 9

    one.game.begin = start_without_keys
    assert one.run()
    assert "ran at speed 2.0" in notes(one)


def test_other_settings_stop_before_the_start(table: MakeTable):
    one = table(Course())
    one.game.other_settings = True
    with pytest.raises(UnknownScreenError, match="standard-rules"):
        _ = one.run()
    assert "start" not in one.game.clicks


def test_a_choice_that_does_not_show_stops_before_the_start(table: MakeTable):
    one = table(Course())
    one.game.refuses_presses = 1
    with pytest.raises(UnknownScreenError, match="does not show"):
        _ = one.run()
    assert "start" not in one.game.clicks


def test_other_civilizations_than_planned_stop_the_batch(table: MakeTable):
    one = table(Course())
    one.game.civilizations = {}
    one.game.write = lambda text: setattr(one.game, "_typed", "Goths" if text == "Celts" else text)
    with pytest.raises(WrongMatchError, match="Civilisations"):
        _ = one.run()
    assert [(line["result"], line["ended"]) for line in one.lines] == [("void", "wrong settings")]


PLAYERS = [
    {"ai": "Canticle", "folder": "ai/player", "civilization": "Franks"},
    {"ai": "AI", "civilization": "Franks"},
]
AI_FOLDER = "resources/_common/ai/"


def our_ai(table: MakeTable, *files: str) -> Table:
    one = table(Course(), Course(), players=PLAYERS)
    folder = one.path.parents[3] / "ai/player"
    folder.mkdir(parents=True)
    for file in files:
        _ = (folder / file).write_text(f"; {file}")
    commit(folder)
    return one


def test_a_file_that_left_our_ai_leaves_the_game_too(table: MakeTable):
    one = our_ai(table, "Canticle.ai", "Canticle.per", "old.per")
    one.game.files[f"{AI_FOLDER}Another.per"] = b"not ours"
    assert one.run()
    assert f"{AI_FOLDER}old.per" in one.game.files
    (one.path.parents[3] / "ai/player/old.per").unlink()
    commit(one.path.parent)
    other = one.path.with_name("second.json")
    _ = other.write_bytes(one.path.read_bytes())
    commit(one.path.parent)
    one.path = other
    assert one.run()
    assert f"{AI_FOLDER}old.per" not in one.game.files
    assert one.game.files[f"{AI_FOLDER}Another.per"] == b"not ours"


def test_the_ai_of_somebody_else_is_not_overwritten_or_read(table: MakeTable):
    one = our_ai(table, "Canticle.ai", "Canticle.per")
    one.game.files[f"{AI_FOLDER}canticle.PER"] = b"not ours"
    get = one.game.get

    def read_no_ai(path: str) -> bytes | None:
        assert not path.lower().endswith((".per", ".ai"))
        return get(path)

    one.game.get = read_no_ai
    with pytest.raises(PlanError, match="somebody else"):
        _ = one.run()
    assert f"{AI_FOLDER}Canticle.ai" not in one.game.files


def test_our_own_ai_is_copied_as_it_is_committed(table: MakeTable):
    players = [
        {"ai": "Canticle", "folder": "ai/player", "civilization": "Franks"},
        {"ai": "AI", "civilization": "Franks"},
    ]
    one = table(Course(), players=players)
    folder = one.path.parents[3] / "ai/player"
    (folder / "parts").mkdir(parents=True)
    _ = (folder / "Canticle.ai").write_bytes(b"")
    _ = (folder / "Canticle.per").write_bytes(b"; ours")
    _ = (folder / "parts/more.per").write_bytes(b"; more")
    with pytest.raises(PlanError, match="Commit this first"):
        _ = one.run()
    commit(folder)
    assert one.run()
    assert one.game.files["resources/_common/ai/Canticle.per"] == b"; ours"
    assert one.game.files["resources/_common/ai/parts/more.per"] == b"; more"
    (first, _second) = cast("list[dict[str, str]]", one.lines[0]["players"])
    assert first["name"] == "Canticle"
    assert len(first["version"]) == 40
