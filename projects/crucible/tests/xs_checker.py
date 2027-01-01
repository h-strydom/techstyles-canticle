"""Runs the checker of the game's script language that comes with the scenario library."""

import subprocess
import sys
from importlib.resources import files
from pathlib import Path

_CHECKER = "dependencies/xs-check/xs-check" + (".exe" if sys.platform == "win32" else "")


def judged(script: Path) -> subprocess.CompletedProcess[str]:
    """Let the checker read a script. A fresh installation holds it as a file that cannot be run, so this is a copy."""
    checker = script.with_name(Path(_CHECKER).name)
    _ = checker.write_bytes((files("AoE2ScenarioParser") / _CHECKER).read_bytes())
    checker.chmod(0o700)
    return subprocess.run([str(checker), str(script)], capture_output=True, text=True, check=False)
