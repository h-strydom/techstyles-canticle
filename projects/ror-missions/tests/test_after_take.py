"""The script that `git take` runs, with git's sh and a made-up uv."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[3] / "after-take.sh"


def _run(folder: Path, uv: str | None) -> subprocess.CompletedProcess[str]:
    """Run a copy of the script from another folder, with nothing but this uv on the PATH."""
    copy, programs = folder / "my copy \\ here", folder / "programs"
    copy.mkdir()
    programs.mkdir()
    _ = shutil.copy(SCRIPT, copy / SCRIPT.name)
    if uv is not None:
        _ = (programs / "uv").write_bytes(f"#!/bin/sh\n{uv}\n".encode())
        (programs / "uv").chmod(0o755)
    sh = shutil.which("dash") or shutil.which("sh")
    assert sh
    return subprocess.run(
        [sh, f"{copy.as_posix()}/{SCRIPT.name}"],
        cwd=folder,
        env={"PATH": str(programs)},
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.skipif(os.name == "nt", reason="the made-up uv is a script of sh")
def test_runs_the_installer_in_its_own_folder(tmp_path: Path) -> None:
    done = _run(tmp_path, 'echo "$PWD"; echo "$@"')
    assert done.returncode == 0
    _, where, asked = done.stdout.splitlines()  # It speaks before uv starts, which can take long.
    assert where.endswith("here")
    assert asked.endswith("ror-missions install --after-take")


@pytest.mark.skipif(os.name == "nt", reason="the made-up uv is a script of sh")
@pytest.mark.parametrize("uv", [None, "exit 1"])
def test_a_run_that_cannot_install_does_not_fail(uv: str | None, tmp_path: Path) -> None:
    done = _run(tmp_path, uv)
    assert done.returncode == 0
    assert "git take again" in done.stdout.splitlines()[-1]


def test_the_script_keeps_its_line_endings_on_windows() -> None:
    assert b"\r" not in SCRIPT.read_bytes()
    asked = ["git", "check-attr", "eol", "--", SCRIPT.name]
    said = subprocess.run(asked, cwd=SCRIPT.parent, capture_output=True, text=True, check=True)
    assert said.stdout.strip().endswith("lf")
