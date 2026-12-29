import subprocess
from pathlib import Path

import pytest

from checks import node, pages_command
from checks.commands import ToolFailedError


def app(repository: Path) -> None:
    source = repository / "projects" / "game" / "screens" / "src"
    source.mkdir(parents=True)
    _ = (source / "index.html").write_text("page", encoding="utf-8")


def installed(_repository: Path) -> None:
    return


@pytest.mark.parametrize(("code", "expected"), [(0, 0), (1, 1)])
def test_each_page_is_built_into_its_program(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int, expected: int
) -> None:
    app(tmp_path)
    ran: list[list[str]] = []

    def run(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        ran.append(command)
        return subprocess.CompletedProcess(command, code)

    monkeypatch.setattr(node, "install", installed)
    monkeypatch.setattr(subprocess, "run", run)
    assert pages_command.main(tmp_path) == expected
    assert str(tmp_path / "projects" / "game" / "src" / "game" / "dist") in ran[0]


def test_without_the_packages_nothing_is_built(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    app(tmp_path)

    def install(_repository: Path) -> None:
        raise ToolFailedError("no network")

    monkeypatch.setattr(node, "install", install)
    assert pages_command.main(tmp_path) == 2
