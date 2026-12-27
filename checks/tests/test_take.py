"""`uv run check --setup` and the `git take` of the owner's copy."""

from pathlib import Path

import pytest

from checks.command import main
from checks.take import BEFORE, TAKE
from repo import Repo


def _setup(repo: Repo, monkeypatch: pytest.MonkeyPatch) -> str:
    monkeypatch.chdir(repo.root)
    assert main(["--setup"]) == 0
    return repo.git("config", "--default", "", "--get", "alias.take")


@pytest.mark.parametrize("before", [None, BEFORE, TAKE])
def test_the_owners_copy_gets_the_alias(before: str | None, repo: Repo, monkeypatch: pytest.MonkeyPatch) -> None:
    _ = repo.git("remote", "add", "agents", repo.root.as_uri())
    if before:
        _ = repo.git("config", "alias.take", before)
    assert _setup(repo, monkeypatch) == TAKE


def test_an_alias_of_the_owner_stays(
    repo: Repo, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _ = repo.git("remote", "add", "agents", repo.root.as_uri())
    _ = repo.git("config", "alias.take", "!echo mine")
    assert _setup(repo, monkeypatch) == "!echo mine"
    assert "left alone" in capsys.readouterr().out


def test_another_copy_gets_no_alias(repo: Repo, monkeypatch: pytest.MonkeyPatch) -> None:
    assert not _setup(repo, monkeypatch)


def test_git_take_runs_the_script_after_the_merge(repo: Repo, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """With a space in the path, and also when the merge brought nothing."""
    repo.write("after-take.sh", "echo ran > ran\n")
    repo.commit()
    copy = Repo(tmp_path / "the owners copy")
    _ = repo.git("clone", "--quiet", "--origin=agents", repo.root.as_uri(), str(copy.root))
    _ = _setup(copy, monkeypatch)
    _ = copy.git("take")
    assert (copy.root / "ran").is_file()
