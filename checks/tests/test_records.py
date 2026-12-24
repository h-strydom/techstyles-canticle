"""What the checks on research records let through, and the list of findings to recheck."""

import pytest

from checks import matches
from checks.command import main, run_checks
from checks.registry import CHECKS
from invented import FINDING, MATCHES, MESSAGE, PLAN, README, RESULTS, finding, match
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
    repo.write(MATCHES, match(commit) + match(commit, result="void", files={}))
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
    assert all("Accepted results" in problem for problem in _problems(records))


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
