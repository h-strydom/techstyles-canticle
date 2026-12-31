"""What the command loads and needs, seen from a process of its own on a made-up home."""

import os
import subprocess
import sys
from pathlib import Path
from typing import override

import pytest

from canticle import campaigns, command

# The libraries of the installer that are compiled, which Windows does not let a take replace while they are loaded.
LOADED = """
import sys
from canticle import command
command.main(["remove", "--all", "--dry-run"])
print("loaded:", sorted({name.partition(".")[0] for name in sys.modules} & {"PIL", "lz4", "miniaudio", "_miniaudio"}))
"""
STATUS = "from canticle import command; raise SystemExit(command.main(['status']))"


def _python(code: str, home: Path, **more: str) -> subprocess.CompletedProcess[str]:
    (home / "Games" / "Age of Empires 2 DE" / "111").mkdir(parents=True)
    environment = dict(os.environ) | {"HOME": str(home), "USERPROFILE": str(home)} | more
    return subprocess.run([sys.executable, "-c", code], env=environment, capture_output=True, text=True, check=False)


def test_the_installer_runs_in_a_process_of_its_own(tmp_path: Path) -> None:
    done = _python(LOADED, tmp_path)
    assert "nothing of ours" in done.stdout, done.stderr
    assert "loaded: []" in done.stdout


def test_without_git_the_status_still_comes(tmp_path: Path) -> None:
    done = _python(STATUS, tmp_path / "home", PATH=str(tmp_path / "no programs"))
    assert done.returncode == 0, done.stdout
    assert "no git" in done.stdout
    assert "not installed" in done.stdout


def test_without_git_update_says_so(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))
    assert command.main(["update"]) == 2
    assert "no git" in capsys.readouterr().out.casefold()


def test_ctrl_c_waits_for_the_installer_to_tidy_up(monkeypatch: pytest.MonkeyPatch) -> None:
    waits: list[int] = []

    class Stopped(subprocess.Popen[bytes]):
        @override
        def wait(self, timeout: float | None = None) -> int:
            waits.append(1)
            if len(waits) == 1:
                raise KeyboardInterrupt
            return super().wait(timeout)

        @override
        def kill(self) -> None:
            raise AssertionError("killed in the middle")

    monkeypatch.setattr(subprocess, "Popen", Stopped)
    with pytest.raises(KeyboardInterrupt):
        _ = campaigns._waited([sys.executable, "-c", "pass"])  # pyright: ignore[reportPrivateUsage] the wait is the point
    assert len(waits) >= 2
