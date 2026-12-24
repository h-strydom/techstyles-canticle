"""COM-7: passwords, keys and tokens. The program betterleaks finds them, and never sends them anywhere."""

import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import TypedDict, cast

from checks.commands import run_to_file, tool
from checks.context import Context
from checks.history import Commit
from checks.private import RULE
from checks.problem import Problem
from checks.tree import decode


class _Location(TypedDict):
    path: str
    start_line: int


class _Match(TypedDict):
    fingerprint: str


class _Finding(TypedDict):
    rule_id: str
    match: _Match
    location: _Location


class _Report(TypedDict):
    findings: list[_Finding] | None


def _scan(folder: Path, *what: str, text: str | None = None) -> list[_Finding]:
    with tempfile.TemporaryDirectory() as reports:
        report_file = Path(reports) / "report.json"
        command = [
            *(tool("betterleaks"), *what, "--silent", "--redact", "--exit-code=0", "--no-allow-signatures"),
            *("--validate=false", "--analyze=false", "--output", str(report_file)),
        ]
        report = cast(
            "_Report",
            run_to_file(command, folder, report_file, text=text, BETTERLEAKS_CONFIG="", BETTERLEAKS_CONFIG_TOML=""),
        )
    return report["findings"] or []


def check_text(folder: Path, text: str, place: str) -> Iterator[Problem]:
    """Check the message of a commit."""
    for finding in _scan(folder, "stdin", text=text):
        yield Problem(place, 0, RULE, f"The message holds a secret ({finding['rule_id']}). Take it out, and change it.")


def _write(target: Path, data: bytes) -> None:
    """Write a copy to scan. Text in UTF-16 becomes UTF-8, because the program does not read it."""
    target.parent.mkdir(parents=True, exist_ok=True)
    text = decode(data)
    _ = target.write_bytes(data if text is None else text.encode())


def _scan_copies(context: Context, copies: Path) -> Iterator[tuple[str, str, _Finding]]:
    """Give the commit, the path and the finding. The files themselves come first, with an empty commit."""
    names: dict[str, Commit] = {}
    for path in context.tree.files:  # Not the ignored files, such as a local .env.
        if context.staged and path in context.settled:
            continue
        _write(copies / "files" / path, (context.tree.root / path).read_bytes())
    for commit, path, data in () if context.staged else context.versions:
        names[commit.hash[:12]] = commit
        _write(copies / commit.hash[:12] / path, data)
    seen: set[tuple[str, str]] = set()
    findings = [(Path(found["location"]["path"]), found) for found in _scan(copies, "fs", ".")]
    order = ["files", *names]
    for place, found in sorted(findings, key=lambda item: order.index(item[0].parts[0])):
        path = place.relative_to(place.parts[0]).as_posix()
        commit = names.get(place.parts[0])
        key = (path, found["match"]["fingerprint"])
        if commit is None or key not in seen:
            yield commit.name if commit else "", path, found
        if commit:
            seen.add(key)


def check(context: Context) -> Iterator[Problem]:
    """Check the files, and every version and message that a push would publish. A secret has no exception."""
    with tempfile.TemporaryDirectory() as folder:
        for commit, path, found in _scan_copies(context, Path(folder)):
            kind = found["rule_id"]
            if commit:
                text = f"This commit adds a secret ({kind}) in {path}. Change it, and make the commit again."
                yield Problem(commit, 0, RULE, text)
            else:
                text = f"This is a secret ({kind}). Take it out. If it was ever shared, change it too."
                yield Problem(path, found["location"]["start_line"], RULE, text)
    if context.staged:
        return
    messages = "\n".join(commit.message for commit in context.commits)
    if any(True for _ in _scan(context.repository, "stdin", text=messages)):
        for commit in context.commits:  # Only now one by one, to name the commit.
            yield from check_text(context.repository, commit.message, commit.name)
