"""Starting other programs in the same way on Windows and Linux."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import cast


class ToolFailedError(Exception):
    """A program that a check needs did not do its work, so the check cannot say yes."""


def tool(name: str) -> str:
    """Find a program that is installed beside this Python."""
    found = shutil.which(name, path=str(Path(sys.executable).parent))
    if found is None:
        raise ToolFailedError(f"{name} is not installed here. Start the checks with: uv run check")
    return found


def attempt(command: list[str], folder: Path, *, text: str | None = None, **more_env: str) -> tuple[int, str, str]:
    """Run a program and return its exit code, what it printed, and its error output."""
    # A Python program on Windows writes UTF-8 to a pipe only when it is told to.
    env = os.environ | {"PYTHONUTF8": "1"} | more_env
    done = subprocess.run(
        command, cwd=folder, env=env, input=text, capture_output=True, encoding="utf-8", errors="replace", check=False
    )
    return done.returncode, done.stdout, done.stderr


def run(
    command: list[str], folder: Path, *, fine: tuple[int, ...] = (0,), text: str | None = None, **more_env: str
) -> str:
    """Run a program and return what it printed. An exit code that is not in `fine` is an error."""
    code, printed, errors = attempt(command, folder, text=text, **more_env)
    if code not in fine:
        raise ToolFailedError(f"{Path(command[0]).stem} stopped with code {code}:\n{printed}{errors}")
    return printed


def run_for_report(command: list[str], folder: Path) -> object:
    """Run a checker that prints JSON, where exit code 1 means that it found problems or that it broke."""
    code, printed, errors = attempt(command, folder)
    if code in {0, 1}:
        try:
            return cast("object", json.loads(printed))
        except json.JSONDecodeError:
            pass
    raise ToolFailedError(f"{Path(command[0]).stem} stopped with code {code} and no report:\n{printed}{errors}")


def run_to_file(
    command: list[str],
    folder: Path,
    report: Path,
    *,
    fine: tuple[int, ...] = (0,),
    text: str | None = None,
    **more_env: str,
) -> object:
    """Run a checker that writes JSON to a file, and return what it wrote."""
    code, printed, errors = attempt(command, folder, text=text, **more_env)
    if code not in fine or not report.is_file():
        raise ToolFailedError(f"{Path(command[0]).stem} stopped with code {code} and no report:\n{printed}{errors}")
    return cast("object", json.loads(report.read_text(encoding="utf-8")))


def git_bytes(folder: Path, *arguments: str, given: str) -> bytes:
    """Run git and return exactly the bytes that it printed."""
    done = subprocess.run(["git", *arguments], cwd=folder, input=given.encode(), capture_output=True, check=False)
    if done.returncode != 0:
        raise ToolFailedError(f"git {arguments[0]} stopped with code {done.returncode}")
    return done.stdout


def git(folder: Path, *arguments: str, fine: tuple[int, ...] = (0,), text: str | None = None) -> str:
    """Run git and return what it printed."""
    return run(["git", "-c", "core.quotepath=off", *arguments], folder, fine=fine, text=text)
