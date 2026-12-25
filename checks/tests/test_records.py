"""What the checks on research records let through, and the list of findings to recheck."""

import pytest

from checks import accepted_commits, matches
from checks.command import check_everything, check_staged, main, run_checks
from checks.registry import CHECKS
from invented import EXPERIMENT, FINDING, MATCHES, MESSAGE, PLAN, README, RESULTS, SECOND, finding, match, plan
from repo import Repo, everything

RECHECK = "\n- 1.3: [results](https://example.org/again)\n"


def _problems(repo: Repo) -> list[str]:
    checks = [check for check in CHECKS if check.name in {"findings", "experiments", "languages"}]
    return [str(problem) for problem in run_checks(everything(repo), checks, print)]


def test_what_may_change_later(records: Repo) -> None:
    """The status, the confidence with a recheck, a deviation, one more match, and a proposed finding."""
    repo = records
    commit = repo.git("rev-parse", "HEAD^")
    text = (repo.root / FINDING).read_text(encoding="utf-8")
    repo.write(
        FINDING, text.replace("moderate", "high").replace("Status: current", "Status: superseded by F-0002") + RECHECK
    )
    repo.write("research/findings/F-0002-gates.md", finding("0002").replace("Status: current", "Status: proposed"))
    repo.write(PLAN, (repo.root / PLAN).read_text(encoding="utf-8") + "\n2026-01-03: one game crashed.\n")
    repo.write(MATCHES, match(commit) + 2 * match(commit, result="void", files={}, seconds=0))
    repo.commit(MESSAGE)
    repo.change("research/findings/F-0002-gates.md", "Walls stop", "Gates stop")
    repo.commit(MESSAGE)
    assert _problems(repo) == []


def test_the_confidence_needs_a_recheck(records: Repo) -> None:
    records.change(FINDING, "moderate", "high")
    (problem,) = _problems(records)
    assert "only together with a new line" in problem


def test_an_abandoned_experiment_needs_no_finding(records: Repo) -> None:
    records.change(RESULTS, "Status: accepted", "Status: proposed")
    text = (records.root / RESULTS).read_text(encoding="utf-8")
    text = text.replace("Outcome: pass", "Outcome: abandoned").replace(
        "[F-0001](../../findings/F-0001-walls.md)", "none"
    )
    records.write(RESULTS, text)
    assert all("accepted ones" in problem for problem in _problems(records))


def test_a_game_update_lists_findings_and_breaks_nothing(
    records: Repo, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(records.root)
    assert main(["--recheck"]) == 0
    assert "No finding needs a recheck" in capsys.readouterr().out
    records.change(README, "1.2", "1.3")
    assert _problems(records) == []
    assert main(["--recheck"]) == 0
    assert f"{FINDING}: tested on 1.2, and the current build is 1.3" in capsys.readouterr().out
    records.write(FINDING, (records.root / FINDING).read_text(encoding="utf-8") + RECHECK)
    assert _problems(records) == []
    assert main(["--recheck"]) == 0
    assert "No finding needs a recheck" in capsys.readouterr().out


@pytest.mark.parametrize("line", ["", "{", "[]", "{}"])
def test_a_damaged_line_is_a_problem(records: Repo, line: str) -> None:
    good = match(records.git("rev-parse", "HEAD^"))
    records.write(MATCHES, good + line + "\n" + good)
    found = [item for item in matches.read_matches(everything(records)) if not isinstance(item, tuple)]
    assert [(problem.line, problem.rule) for problem in found] == [(2, "RUN-4"), (3, "RUN-4")]


def test_two_branches_with_the_same_numbers(records: Repo) -> None:
    """A plan without matches and a reviewed finding move to the next number."""
    repo = records
    folder, second = f"{EXPERIMENT[:-6]}-gates", "research/findings/F-0001-gates.md"
    repo.write(f"{folder}/plan.md", plan())
    repo.write(second, finding().replace("(https://example.org/walls)", "(../README.md)"))
    repo.commit(MESSAGE)
    assert len(_problems(repo)) == 4
    for old, new in ((f"{folder}/plan.md", f"{SECOND}/plan.md"), (second, second.replace("0001", "0002"))):
        text = (repo.root / old).read_text(encoding="utf-8")
        repo.remove(old)
        repo.write(new, text.replace("EXP-20260102-01", "EXP-20260102-02").replace("F-0001", "F-0002"))
    repo.commit(MESSAGE)
    repo.change(second.replace("0001", "0002"), "(../README.md)", "(../../README.md)")
    repo.change(f"{SECOND}/plan.md", "after 40 games", "after 50 games")
    repo.commit(MESSAGE)
    assert _problems(repo) == []


def test_two_played_experiments_with_the_same_number(records: Repo) -> None:
    repo = records
    folder = f"{EXPERIMENT[:-6]}-gates"
    repo.write(f"{folder}/plan.md", plan())
    repo.commit(MESSAGE)
    line = match(repo.git("rev-parse", "HEAD"), files={"0001.aoe2record": "3" * 64})
    repo.write(f"{folder}/matches-20260103.jsonl", line)
    repo.commit(MESSAGE)
    problems = _problems(repo)
    assert len(problems) == 2
    assert "`- Same number as EXP-20260102-01-walls`" in problems[0]
    text = (repo.root / folder / "plan.md").read_text(encoding="utf-8")
    repo.write(f"{folder}/plan.md", text + "\n- Same number as EXP-20260102-01-walls\n")
    repo.commit(MESSAGE)
    assert _problems(repo) == []


def test_an_accepted_commit_does_not_come_back_in_a_merge(records: Repo, monkeypatch: pytest.MonkeyPatch) -> None:
    repo = records
    names = {"findings", "commits"}
    monkeypatch.setattr("checks.command.CHECKS", [check for check in CHECKS if check.name in names])
    _ = repo.git("branch", "work")
    repo.change(FINDING, "Walls stop", "Walls never stop")
    repo.commit(MESSAGE)
    accepted = {repo.git("rev-parse", "HEAD"): "published before the check"}
    monkeypatch.setattr(accepted_commits, "ACCEPTED", accepted)
    _ = repo.git("switch", "--quiet", "work")
    repo.write("research/notes.md", "# Notes\n")
    repo.commit(MESSAGE)
    _ = repo.git("merge", "--quiet", "--no-ff", "--message", "Merge branch 'main'", "main")
    assert check_everything(repo.root, print) == []


@pytest.mark.parametrize(
    ("name", "refused"),
    [("end.png", False), ("end.jpg", False), ("game.aoe2record", True), ("state.xsdat", True), ("notes.txt", True)],
)
def test_two_matches_may_share_only_a_picture(records: Repo, name: str, refused: bool) -> None:
    """A page of the game can look the same after two matches. Anything else would be one match counted twice."""
    commit = records.git("rev-parse", "HEAD^")
    lines = [
        match(commit, files={f"{number}.aoe2record": str(number) * 64, f"{number}-{name}": "a" * 64})
        for number in (1, 2)
    ]
    records.write(MATCHES, "".join(lines))
    found = [item for item in matches.read_matches(everything(records)) if not isinstance(item, tuple)]
    assert [problem.rule for problem in found] == (["RUN-4"] if refused else [])


@pytest.mark.parametrize(("result", "refused"), [(1, True), ("draw", True), ("void", False)])
def test_a_match_that_counts_has_more_than_pictures(records: Repo, result: object, refused: bool) -> None:
    line = match(records.git("rev-parse", "HEAD^"), result=result, files={"end.png": "a" * 64})
    records.write(MATCHES, line)
    found = [item for item in matches.read_matches(everything(records)) if not isinstance(item, tuple)]
    assert [problem.rule for problem in found] == (["RUN-8"] if refused else [])


@pytest.mark.parametrize(
    ("name", "digest", "refused"),
    [("notes.txt", "a" * 64, True), ("0001.aoe2record", matches.EMPTY_FILE, True), ("state.xsdat", "a" * 64, False)],
)
def test_a_match_that_counts_has_a_recording_or_a_file_of_its_script(
    records: Repo, name: str, digest: str, refused: bool
) -> None:
    line = match(records.git("rev-parse", "HEAD^"), files={"end.png": "b" * 64, name: digest})
    records.write(MATCHES, line)
    found = [item for item in matches.read_matches(everything(records)) if not isinstance(item, tuple)]
    assert [problem.rule for problem in found] == (["RUN-8"] if refused else [])


def test_match_files_are_read_once(records: Repo) -> None:
    """A private detail in a committed match file is a problem of its commit. The hook looks at it when it is staged."""
    private = [check for check in CHECKS if check.name == "private"]
    commit = records.git("rev-parse", "HEAD^")
    text = match(commit, settings={"server": "192.168" + ".0.5"}, files={"0002.aoe2record": "2" * 64})
    records.write(MATCHES.replace("0103", "0104"), text)
    _ = records.git("add", "--all")
    assert [problem.rule for problem in check_staged(records.root, print) if problem.rule == "COM-7"] == ["COM-7"]
    records.commit(MESSAGE)
    assert [problem.rule for problem in check_staged(records.root, print) if problem.rule == "COM-7"] == []
    (problem,) = run_checks(everything(records), private, print)
    assert problem.path.startswith("commit ")
