"""`uv run catalogue`: show every shared part in the browser.

It stands with the checks because they know how to get Node.js and the packages safely.
"""

import subprocess
import sys
from pathlib import Path

from checks import node
from checks.commands import ToolFailedError
from checks.settings import CATALOGUE, PROJECT_CATALOGUES


def page_folder(repository: Path) -> str:
    """Give the folder of the catalogue of a project, or of the shared parts when no project has its own."""
    found = sorted(page for pattern in PROJECT_CATALOGUES for page in repository.glob(pattern))
    return f"{found[0].parent.relative_to(repository).as_posix()}/" if found else CATALOGUE


def main(arguments: list[str] | None = None) -> int:
    """Serve the catalogue until Ctrl+C. Arguments go to Vite, such as `--port 4000`."""
    repository = Path(__file__).parents[3]
    extra = sys.argv[1:] if arguments is None else arguments
    try:
        command = node.command(repository, "vite/bin/vite.js", page_folder(repository), "--open", *extra)
    except ToolFailedError as error:
        print(error)
        return 2
    try:
        return subprocess.run(command, cwd=repository, check=False).returncode
    except KeyboardInterrupt:
        return 0
