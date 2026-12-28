"""Node.js and the programs from npm. Node comes through uv, and npm installs what package-lock.json names."""

import hashlib
import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import cast

from nodejs_wheel.executable import ROOT_DIR

from checks.commands import ToolFailedError, run

NODE_HOME = Path(ROOT_DIR)
NODE = NODE_HOME / ("node.exe" if sys.platform == "win32" else "bin/node")
NPM = NODE_HOME / "lib" / "node_modules" / "npm" / "bin" / "npm-cli.js"
MODULES = "node_modules"
STAMP = ".canticle-installed"
REGISTRY = "https://registry.npmjs.org/"
NPMRC = frozenset({"ignore-scripts=true", "save-exact=true"})


def from_elsewhere(lock: str) -> Iterator[str]:
    """Give each address in a lock file that is not the npm registry. A link to a package of ours has none."""
    whole = cast("dict[str, object]", json.loads(lock))
    packages = cast("dict[str, dict[str, object]]", whole.get("packages", {}))
    for package in packages.values():
        address = package.get("resolved")
        if address is not None and not package.get("link") and not str(address).startswith(REGISTRY):
            yield str(address)


def npmrc_lines(text: str) -> Iterator[tuple[int, str]]:
    """Give each line of an .npmrc that is not one of our two: another one could name another registry."""
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip() and line.strip() not in NPMRC:
            yield number, line.strip()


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


def is_installed(repository: Path) -> bool:
    """Say whether what is installed is what the package files ask for."""
    done = repository / MODULES / STAMP
    return done.is_file() and done.read_text(encoding="utf-8") == stamp(repository)


def _refuse_other_sources(repository: Path) -> None:
    npmrc = repository / ".npmrc"
    wrong = [line for _, line in npmrc_lines(npmrc.read_text(encoding="utf-8"))] if npmrc.is_file() else []
    wrong += from_elsewhere((repository / "package-lock.json").read_text(encoding="utf-8"))
    if wrong:
        raise ToolFailedError(f"Packages come from the npm registry only. Nothing is installed with: {wrong[0]}")


def install(repository: Path) -> None:
    """Install the locked packages, when they differ from what is there. No script of a package runs."""
    if not (repository / "package-lock.json").is_file():
        raise ToolFailedError("There is TypeScript here and no package-lock.json at the root.")
    if is_installed(repository):
        return
    _refuse_other_sources(repository)
    command = [str(NODE), str(NPM), "ci", "--ignore-scripts", "--no-audit", "--no-fund"]
    _ = run(command, repository)
    _ = (repository / MODULES / STAMP).write_text(stamp(repository), encoding="utf-8")


def command(repository: Path, script: str, *arguments: str) -> list[str]:
    """Give the command that runs a program of an installed package, such as `typescript/bin/tsc`."""
    install(repository)
    return [str(NODE), str(repository / MODULES / script), *arguments]
