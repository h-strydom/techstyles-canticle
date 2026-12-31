"""The command, its options and the hooks."""

import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from checks import accepted_commits
from checks.command import HOOKS, check_everything, check_message, check_staged, main
from checks.commands import ToolFailedError, run, run_for_report, run_to_file, tool
from checks.registry import CHECKS, OPTIONS
from checks.tested import base_of_the_change
from repo import MESSAGE, ROOT, TRAILER, Repo

READER = "tools/scenarios/src/scenarios/reader.py"
FIX = f"fix(tools/scenarios): read empty lines\n\nThey stopped it.\n\n{TRAILER}\n"


def _staged(repo: Repo) -> set[str]:
    """Return the rules that the quick run reports. The small repository has only one rule file, so not WRI-3."""
    return {problem.rule for problem in check_staged(repo.root, print)} - {"WRI-3"}


@pytest.fixture
def message(repo: Repo, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Give the file in which git hands over a message, and an invented author."""
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_NAME", "Someone")
        monkeypatch.setenv(f"GIT_{who}_EMAIL", repo.author)
    return tmp_path / "message"


def _refused(repo: Repo, file: Path, text: str) -> set[str]:
    _ = file.write_text(text, encoding="utf-8")
    return {problem.rule for problem in check_message(repo.root, file)}


def test_quick_run_looks_at_what_is_staged(repo: Repo) -> None:
    assert _staged(repo) == set()
    repo.write("scripts/notes.md", "# Notes\n")
    assert _staged(repo) == set()
    _ = repo.git("add", "scripts/notes.md")
    repo.remove("scripts/notes.md")
    assert _staged(repo) == {"LAY-6"}


def test_quick_run_sees_a_staged_edit_of_a_borrowed_file(repo: Repo) -> None:
    repo.write("borrowed/letters/letters.txt", "d\n")
    assert _staged(repo) == set()
    _ = repo.git("add", "borrowed")
    assert _staged(repo) == {"BOR-3"}


def test_quick_run_before_the_first_commit(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    _ = repo.git("init", "--quiet")
    repo.write("scripts/notes.md", "# Notes\n")
    repo.write("pyproject.toml", (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    _ = repo.git("add", "--all")
    assert "LAY-6" in _staged(repo)


def test_message_hook(repo: Repo, message: Path) -> None:
    assert _refused(repo, message, MESSAGE) == set()
    assert _refused(repo, message, MESSAGE + "# On branch main\n# ------------------------ >8 ---\ndiff #1\n") == set()
    assert _refused(repo, message, "notes\n") == {"COM-1", "COM-2"}
    assert _refused(repo, message, MESSAGE + "See https://claude" + ".ai/code/session_invented\n") == {"COM-7"}
    assert _refused(repo, message, MESSAGE + "Seen on 192.168" + ".0.5\n") == {"COM-7"}


def test_message_hook_asks_for_a_test_with_a_fix(repo: Repo, message: Path) -> None:
    repo.write(READER, "")
    _ = repo.git("add", "--all")
    assert _refused(repo, message, FIX) == {"TST-1"}
    repo.write("tools/scenarios/tests/test_empty.py", "")
    _ = repo.git("add", "--all")
    assert _refused(repo, message, FIX) == set()
    repo.commit(FIX)
    assert _refused(repo, message, FIX) == set(), "the same commit again, with --amend"


def test_message_hook_during_a_merge(repo: Repo, message: Path) -> None:
    _ = repo.git("switch", "--quiet", "--create", "work")
    repo.commit()
    _ = repo.git("switch", "--quiet", "main")
    _ = repo.git("merge", "--quiet", "--no-ff", "--no-commit", "work")
    assert _refused(repo, message, "Merge branch 'work'\n") == set()


def test_message_hook_when_a_merge_with_a_conflict_is_amended(repo: Repo, message: Path) -> None:
    _ = repo.git("switch", "--quiet", "--create", "work")
    repo.write(READER, "ours = 1\n")
    repo.commit()
    _ = repo.git("switch", "--quiet", "main")
    repo.write(READER, "theirs = 1\n")
    repo.commit()
    _ = repo.git("merge", "--quiet", "--no-commit", "--strategy=ours", "work")
    repo.write(READER, "both = 1\n")
    repo.commit("Merge branch 'work'\n")
    assert _refused(repo, message, "Merge branch 'work'\n") == set()


def test_message_hook_looks_at_the_author(repo: Repo, message: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", "someone" + "@mail.test")
    assert _refused(repo, message, MESSAGE) == {"COM-7"}


def test_exit_codes(repo: Repo, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.chdir(repo.root)
    monkeypatch.setattr("checks.command.CHECKS", [check for check in CHECKS if check.name == "layout"])
    assert main([]) == 0
    assert main(["--staged"]) == 0
    repo.write("scripts/notes.md", "# Notes\n")
    assert main([]) == 1
    assert "scripts/notes.md:1: LAY-6: " in capsys.readouterr().out
    monkeypatch.chdir(repo.root.parent)
    assert main([]) == 2
    assert "nothing is decided" in capsys.readouterr().out


def test_message_option(repo: Repo, message: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(repo.root)
    _ = message.write_text("notes\n", encoding="utf-8")
    assert main(["--message", str(message)]) == 1


def test_setup_uses_the_hooks_in_the_repository(repo: Repo, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(repo.root)
    assert main(["--setup"]) == 0
    assert repo.git("config", "--local", "core.hooksPath") == HOOKS


@pytest.mark.parametrize(("hook", "option"), [("pre-commit", "--staged"), ("commit-msg", "--message")])
def test_hooks_start_an_option_that_exists(hook: str, option: str) -> None:
    file = ROOT / HOOKS / hook
    text = file.read_bytes().decode()
    assert option in OPTIONS
    assert f"check {option}" in text
    assert text.startswith("#!/bin/sh\n")
    assert os.name == "nt" or file.stat().st_mode & stat.S_IXUSR


def test_a_program_that_fails_does_not_count_as_a_pass(tmp_path: Path) -> None:
    with pytest.raises(ToolFailedError, match="stopped with code"):
        _ = run(["git", "no-such-command"], tmp_path)


def test_changed_lines_need_a_main_branch(repo: Repo) -> None:
    _ = repo.git("branch", "--move", "main", "other")
    with pytest.raises(ToolFailedError, match="no branch main"):
        _ = base_of_the_change(repo.root)


def test_a_copy_with_a_part_of_the_commits_says_so(repo: Repo, tmp_path: Path) -> None:
    repo.commit()
    _ = repo.git("clone", "--quiet", "--depth=1", repo.root.as_uri(), str(tmp_path / "part"))
    with pytest.raises(ToolFailedError, match="git fetch --unshallow"):
        _ = check_everything(tmp_path / "part", print)


def test_message_with_a_comment_line_is_read_as_git_keeps_it(repo: Repo) -> None:
    """With -m, git keeps lines that start with #. This runs the real hook."""
    hook = repo.root.parent / "hooks" / "commit-msg"
    hook.parent.mkdir()
    _ = hook.write_bytes(f'#!/bin/sh\nexec "{Path(tool("check")).as_posix()}" --message "$1"\n'.encode())
    hook.chmod(0o755)
    _ = repo.git("config", "core.hooksPath", hook.parent.as_posix())
    kept = MESSAGE + "\n# Seen on 192.168" + ".0.5\n"
    with pytest.raises(subprocess.CalledProcessError):
        _ = repo.git("commit", "--allow-empty", "--message", kept)
    _ = repo.git("commit", "--allow-empty", "--message", MESSAGE)


def test_a_published_commit_can_be_accepted(repo: Repo, monkeypatch: pytest.MonkeyPatch) -> None:
    repo.commit("notes")
    monkeypatch.setattr("checks.command.CHECKS", [check for check in CHECKS if check.name == "commits"])
    assert {problem.rule for problem in check_everything(repo.root, print)} == {"COM-1", "COM-2"}
    monkeypatch.setattr(accepted_commits, "ACCEPTED", {repo.git("rev-parse", "HEAD"): "published before the check"})
    assert check_everything(repo.root, print) == []
    monkeypatch.setattr(accepted_commits, "ACCEPTED", {"0" * 40: "published before the check"})
    assert "CHK-4" in {problem.rule for problem in check_everything(repo.root, print)}


@pytest.mark.parametrize("printed", ["", "[", "[]", '{"version": "1", "generalDiagnostics": []}'])
def test_a_checker_that_broke_says_why(tmp_path: Path, printed: str) -> None:
    """Exit code 1 means problems. Without any in its report, the checker broke."""
    report = tmp_path / "report.json"
    broken = (
        "import sys; from pathlib import Path; print(sys.argv[1]); Path(sys.argv[2]).write_text(sys.argv[1]);"
        "print('EISDIR: lstat N:', file=sys.stderr); sys.exit(1)"
    )
    command = [sys.executable, "-c", broken, printed, str(report)]
    with pytest.raises(ToolFailedError, match="EISDIR: lstat N:"):
        _ = run_for_report(command, tmp_path)
    with pytest.raises(ToolFailedError, match="EISDIR: lstat N:"):
        _ = run_to_file(command, tmp_path, report, fine=(0, 1))
    report.unlink()
    with pytest.raises(ToolFailedError, match="EISDIR: lstat N:"):
        _ = run_to_file([*command[:-1], str(tmp_path / "elsewhere")], tmp_path, report, fine=(0, 1))


def test_everything_is_checked_before_a_push() -> None:
    lines = (ROOT / HOOKS / "pre-push").read_text(encoding="utf-8").splitlines()
    assert lines[-1] == "exec uv run --locked check"


def test_a_program_that_cannot_start_says_so(tmp_path: Path) -> None:
    damaged = tmp_path / "damaged.exe"
    _ = damaged.write_bytes(b"\0")
    damaged.chmod(0o755)
    with pytest.raises(ToolFailedError, match="damaged could not start"):
        _ = run([str(damaged)], tmp_path)


def test_types_are_not_right_when_no_file_was_read(repo: Repo) -> None:
    settings = (repo.root / "pyproject.toml").read_text(encoding="utf-8")
    repo.write("pyproject.toml", settings.replace("[tool.basedpyright]", '[tool.basedpyright]\ninclude = ["nowhere"]'))
    with pytest.raises(ToolFailedError, match="read no files"):
        _ = check_everything(repo.root, print)
