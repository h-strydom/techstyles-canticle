"""`uv run pages`: build the screens of each program, into the folder from which the program shows them.

It stands with the checks because they know how to get Node.js and the packages safely.
"""

import subprocess
from pathlib import Path

from checks import node
from checks.commands import ToolFailedError
from checks.settings import APP_PAGES


def main(repository: Path | None = None) -> int:
    """Build every page. 0 means that all were built."""
    repository = repository or Path(__file__).parents[3]
    for page in sorted(repository.glob(APP_PAGES)):
        project = page.parents[2]
        source = page.parent.relative_to(repository).as_posix()
        target = project / "src" / project.name / "dist"
        try:
            command = node.command(
                repository,
                "vite/bin/vite.js",
                *("build", source, "--base", "./", "--outDir", str(target), "--emptyOutDir", "--logLevel", "error"),
            )
        except ToolFailedError as error:
            print(error)
            return 2
        if subprocess.run(command, cwd=repository, check=False).returncode:
            return 1
    return 0
