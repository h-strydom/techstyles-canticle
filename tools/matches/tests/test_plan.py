from collections.abc import Callable
from pathlib import Path

import pytest
from game_table import PLAN, commit

from matches.plan import PlanError, read
from matches.script import map_text, script_text

type MakeBatch = Callable[..., Path]
AI = {"ai": "AI", "civilization": "Franks"}


def test_a_complete_plan(make_batch: MakeBatch):
    batch = read(make_batch())
    assert (batch.matches, batch.map, batch.speed, batch.time_limit) == (1, "Arabia", 8, 900)
    assert len(batch.commit) == 40
    assert batch.players[1].ai == "AI (CD version)"


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("- Pass: b\n", "", "Pass"),
        ("- Pass: b\n", "- Pass: b\n- Pass: c\n", "Pass"),
        ("- Pass: b", "- Pass: \u2026", "Pass"),
        ("- Found: nothing", "- Found: something", "Found"),
        ("- Stop: 2", "- Stop: when it is enough", "Stop"),
        ("# EXP-20260101-01", "# EXP-20260101-02", "title"),
        ("a question?", "... the question?", "title"),
        ("Play.", "", "Method"),
        ("Play.", "... how", "Method"),
        ("## Deviations\n", "", "Deviations"),
        ("## Deviations\n", "## Deviations\n\n## More\n", "Deviations"),
        ("- Pass: b", "- Pass: ... the exact rule", "Pass"),
        ("- Review: somebody else", "- Review: not yet", "RES-3"),
    ],
)
def test_an_incomplete_plan_is_refused(make_batch: MakeBatch, old: str, new: str, message: str):
    with pytest.raises(PlanError, match=message):
        _ = read(make_batch(PLAN.replace(old, new)))


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"matches": 0}, "whole number"),
        ({"matches": None}, "whole number"),
        ({"map": ""}, "must be a text"),
        ({"map": "../Arabia"}, "name of a map"),
        ({"difficulty": "Mad"}, "one of: Easiest"),
        ({"time_limit": 6001}, "at most 6000"),
        ({"speed": 3}, "one of: 2, 4, 8"),
        ({"players": [AI]}, "two players"),
        ({"players": AI}, "must be a list"),
        ({"players": ["AI", AI]}, "not an object"),
        ({"players": [{**AI, "version": "1"}, AI]}, "no folder"),
        ({"players": [{**AI, "ai": "Other"}, AI]}, 'a "version"'),
        ({"players": [{**AI, "ai": "Ours", "folder": "../other"}, AI]}, "folder ai/"),
        ({"players": [{**AI, "team": 1}, AI]}, "unknown names: team"),
        ({"most_computer_orders": -1}, "0 or more"),
        ({"most_computer_orders": True}, "0 or more"),
        ({"weather": "rain"}, "unknown names: weather"),
    ],
)
def test_a_wrong_batch_is_refused(make_batch: MakeBatch, changes: dict[str, object], message: str):
    with pytest.raises(PlanError, match=message):
        _ = read(make_batch(**changes))


def test_what_is_not_committed_is_refused(make_batch: MakeBatch):
    path = make_batch()
    _ = path.write_text(path.read_text() + "\n")
    with pytest.raises(PlanError, match="Commit this first"):
        _ = read(path)
    with pytest.raises(PlanError, match="no file"):
        _ = read(path.with_name("other.json"))
    _ = path.write_text("{")
    commit(path.parent)
    with pytest.raises(PlanError, match="not JSON"):
        _ = read(path)


def test_the_plan_is_read_from_its_own_repository(make_batch: MakeBatch, monkeypatch: pytest.MonkeyPatch):
    path = make_batch()
    monkeypatch.setenv("GIT_DIR", str(path.parent / "another repository"))
    assert read(path).matches == 1


def test_a_batch_outside_an_experiment_is_refused(make_batch: MakeBatch):
    path = make_batch()
    folder = path.parents[3] / "tools"
    folder.mkdir()
    for file in (path, path.with_name("plan.md")):
        _ = (folder / file.name).write_bytes(file.read_bytes())
    commit(folder)
    with pytest.raises(PlanError, match="folder of an experiment"):
        _ = read(folder / path.name)


def test_only_the_deviations_may_change_later(make_batch: MakeBatch):
    path = make_batch()
    plan = path.with_name("plan.md")
    _ = plan.write_text(PLAN + "\n- The server was slow.\n", encoding="utf-8")
    commit(path.parent)
    before = read(path).commit
    _ = plan.write_text(PLAN.replace("- Pass: b", "- Pass: easier"), encoding="utf-8")
    commit(path.parent)
    with pytest.raises(PlanError, match="changed after"):
        _ = read(path)
    assert before


def test_an_ai_of_somebody_else_is_only_a_name_and_a_version(make_batch: MakeBatch):
    batch = read(make_batch(players=[{**AI, "ai": "Other", "version": "2.1"}, AI]))
    assert (batch.players[0].version, batch.players[0].folder) == ("2.1", None)


def test_the_map_and_the_script():
    assert map_text("Arabia") == b"#includeXS canticle-match.xs\n#include_drs Arabia.rms\n"
    script = script_text(900, b"").decode()
    assert "const int cLimit = 900;" in script
    assert "cLimit = 0;" not in script
