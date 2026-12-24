"""A small repository that passes every check. Each example breaks one rule in it."""

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

from checks.context import Context
from checks.tree import working_tree

ROOT = Path(__file__).parents[2]

TRAILER = "Ticket: 1"
MESSAGE = f"feat(tools/scenarios): read a scenario\n\nA mission starts from one.\n\n{TRAILER}\n"

INDEX = """# Standards

## Marks

| Mark | Meaning |
|---|---|
| common practice | Many do it |
| our own judgement | We chose it |

## Checks

| Check | Meaning |
|---|---|
| in place | It works |
| planned (#7) | It comes later |
| reviewer | A person looks |

## Files

| File | Ids | About |
|---|---|---|
| [size.md](size.md) | SIZ | Size |
"""

RULES = """# Size

### SIZ-1

A file is short.

- Source: none
- Mark: our own judgement
- Check: in place (`size`)

### SIZ-9

A name is clear.

- Source: none
- Mark: common practice
- Check: reviewer
"""

DECISION = """# 0001: Use one repository

Status: accepted
Date: 2026-01-02

## Context

There were several.

## Decision

We use one.

## Consequences

It is easy to search.
"""

PACKAGE = """[project]
name = "{name}"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = []
"""

READER = '''"""Reading a scenario."""


def first_word(line: str) -> str:
    """Return the first word of a line."""
    return line.partition(" ")[0]
'''

# The package is not installed, so its tests find it like this.
CONFTEST = """import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
"""

READER_TEST = """from scenarios.reader import first_word


def test_first_word() -> None:
    assert first_word("two words") == "two"
"""

CLEAN = {
    "AGENTS.md": "# For agents\n\nRead the [rules](standards/README.md). Run `uv run check`.\n",
    "standards/README.md": INDEX,
    "standards/size.md": RULES,
    "standards/decisions/0001-one-repository.md": DECISION,
    "tools/scenarios/pyproject.toml": PACKAGE.format(name="scenarios"),
    "tools/scenarios/src/scenarios/__init__.py": "",
    "tools/scenarios/src/scenarios/py.typed": "",
    "tools/scenarios/src/scenarios/reader.py": READER,
    "tools/scenarios/tests/conftest.py": CONFTEST,
    "tools/scenarios/tests/test_reader.py": READER_TEST,
    "borrowed/README.md": "# borrowed\n",
    "borrowed/letters/ORIGIN.md": "Source: https://example.org/letters\nVersion: 1\nDate: 2026-01-02\n",
    "borrowed/letters/LICENSE": "Do what you like.\n",
    "borrowed/letters/letters.txt": "a b c\n",
}


@dataclass
class Repo:
    """A repository in a temporary folder, with the settings of the real one."""

    root: Path
    author: str = "someone@example.invalid"
    line_ending: str = "\n"

    def git(self, *arguments: str) -> str:
        """Run git as an invented person, and conftest.py keeps the settings of this computer out."""
        env = os.environ | {
            **{f"GIT_{who}_NAME": "Someone" for who in ("AUTHOR", "COMMITTER")},
            **{f"GIT_{who}_EMAIL": self.author for who in ("AUTHOR", "COMMITTER")},
            **{f"GIT_{who}_DATE": "2026-01-02T12:00:00+0000" for who in ("AUTHOR", "COMMITTER")},
        }
        done = subprocess.run(["git", *arguments], cwd=self.root, env=env, capture_output=True, text=True, check=True)
        return done.stdout.strip()

    def write(self, path: str, text: str) -> None:
        """Write a file, with the line endings of this repository."""
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        _ = file.write_bytes(text.replace("\n", self.line_ending).encode())

    def change(self, path: str, old: str, new: str) -> None:
        """Replace a piece of a file."""
        text = (self.root / path).read_text(encoding="utf-8")
        assert old in text
        self.write(path, text.replace(old, new))

    def remove(self, path: str) -> None:
        """Delete a file."""
        (self.root / path).unlink()

    def package(self, folder: str, code: str, name: str = "") -> None:
        """Write a package with one module."""
        name = name or folder.rpartition("/")[2]
        self.write(f"{folder}/pyproject.toml", PACKAGE.format(name=name))
        self.write(f"{folder}/src/{name}/__init__.py", code)

    def commit(self, message: str = MESSAGE) -> None:
        """Commit everything."""
        _ = self.git("add", "--all")
        _ = self.git("commit", "--quiet", "--allow-empty", "--no-verify", "--message", message)


def clean_repo(folder: Path, line_ending: str = "\n") -> Repo:
    """Make the repository that breaks nothing."""
    folder.mkdir()
    repo = Repo(folder, line_ending=line_ending)
    _ = repo.git("init", "--quiet", "--initial-branch=main")
    _ = repo.git("config", "core.autocrlf", "false")
    settings = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    # The package is not installed, so the type checker finds it like this.
    settings = settings.replace("extraPaths = [", 'extraPaths = ["tools/scenarios/src", ')
    repo.write("pyproject.toml", settings)
    for path, text in CLEAN.items():
        repo.write(path, text)
    repo.commit()
    return repo


def everything(repo: Repo) -> Context:
    """Look at a repository as the full run does, with the two rules that its standards have."""
    claims = {"size": frozenset({"SIZ-1"}), "copies": frozenset[str]()}
    return Context(repo.root, working_tree(repo.root), claims=claims)
