"""Node.js and the programs from npm. Node comes through uv, and npm installs what package-lock.json names."""

import hashlib
import sys
from collections.abc import Iterator
from pathlib import Path

from nodejs_wheel.executable import ROOT_DIR

from checks.commands import ToolFailedError, run

NODE_HOME = Path(ROOT_DIR)
NODE = NODE_HOME / ("node.exe" if sys.platform == "win32" else "bin/node")
NPM = NODE_HOME / "lib" / "node_modules" / "npm" / "bin" / "npm-cli.js"
MODULES = "node_modules"
STAMP = ".canticle-installed"


def _package_files(repository: Path) -> Iterator[Path]:
    yield repository / "package-lock.json"
    yield repository / "package.json"
    for pattern in ("*/*/package.json", "*/*/*/package.json"):
        yield from (file for file in sorted(repository.glob(pattern)) if MODULES not in file.parts)


def stamp(repository: Path) -> str:
    """Return a sum of everything that decides what npm installs."""
    total = hashlib.sha256()
    for file in _package_files(repository):
        if file.is_file():
            total.update(file.relative_to(repository).as_posix().encode())
            total.update(file.read_bytes().replace(b"\r\n", b"\n"))
    return total.hexdigest()


def install(repository: Path) -> None:
    """Install the locked packages, when they differ from what is there. No script of a package runs."""
    if not (repository / "package-lock.json").is_file():
        raise ToolFailedError("There is TypeScript here and no package-lock.json at the root.")
    done = repository / MODULES / STAMP
    wanted = stamp(repository)
    if done.is_file() and done.read_text(encoding="utf-8") == wanted:
        return
    command = [str(NODE), str(NPM), "ci", "--ignore-scripts", "--no-audit", "--no-fund"]
    _ = run(command, repository)
    _ = done.write_text(wanted, encoding="utf-8")


def command(repository: Path, script: str, *arguments: str) -> list[str]:
    """Give the command that runs a program of an installed package, such as `typescript/bin/tsc`."""
    install(repository)
    return [str(NODE), str(repository / MODULES / script), *arguments]
