"""What the recorder writes down. Python traces no hook of its own, so here the tests call it themselves."""

import importlib.util
import os
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import cast

import pytest

from checks import reads

RECORDER = Path(reads.__file__).with_name("recorder.py")
type Hook = Callable[[str, tuple[object, ...]], None]


@pytest.fixture
def recorder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[ModuleType, Hook]:
    """Load a recorder of its own, whose hook hears only what the test says."""
    hooks: list[Hook] = []
    monkeypatch.setenv("COVERAGE_FILE", str(tmp_path / "data"))
    monkeypatch.setattr(sys, "addaudithook", hooks.append)
    spec = importlib.util.spec_from_file_location("recorder_alone", RECORDER)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, hooks[0]


def written(folder: Path) -> dict[str, set[str]]:
    return reads.read(folder / reads.READS)


def test_files_and_folders_are_written_down_with_their_full_path(
    recorder: tuple[ModuleType, Hook], tmp_path: Path
) -> None:
    _, hook = recorder
    hook("open", ("a.txt", "r", 0))
    hook("open", (b"b.txt", "r", 0))
    hook("open", (3, "r", 0))  # a file that is open already
    hook("os.listdir", (str(tmp_path),))
    hook("os.scandir", (None,))
    hook("os.scandir", (4,))
    hook("something else", ())
    found = written(tmp_path)
    assert found[reads.OPENED] == {os.path.abspath(each) for each in ("a.txt", "b.txt")}  # noqa: PTH100 as it does
    assert found[reads.LISTED] == {str(tmp_path), str(Path.cwd())}


def test_a_program_is_written_down_unless_it_reads_nothing_of_ours(
    recorder: tuple[ModuleType, Hook], tmp_path: Path
) -> None:
    _, hook = recorder
    own = Path(tempfile.gettempdir()) / "made-by-the-test"
    for program in ("uname", str(own), "git", None):
        hook("subprocess.Popen", (program, [], None, None))
    assert written(tmp_path)[reads.STARTED] == {"git", "?"}


def test_a_module_that_was_not_found_is_looked_for_at_the_end_and_then_nothing_more_counts(
    recorder: tuple[ModuleType, Hook], tmp_path: Path
) -> None:
    module, hook = recorder
    hook("import", ("checks.not_there_yet", None, None, None, None))
    cast("Callable[[], None]", module.pytest_unconfigure)()
    hook("open", ("later.txt", "r", 0))
    found = written(tmp_path)[reads.OPENED]
    assert str(RECORDER.with_name("not_there_yet.py")) in found
    assert reads.__file__ in found
    assert not any(path.endswith("later.txt") for path in found)
