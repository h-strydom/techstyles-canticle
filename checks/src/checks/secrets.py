"""COM-7: passwords, keys and tokens. The program betterleaks finds them, and never sends them anywhere."""

import json
import shutil
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from checks.commands import run, tool
from checks.context import Context
from checks.history import has_commits
from checks.private import EXCEPTION, RULE
from checks.problem import Problem


class _Location(TypedDict):
    path: NotRequired[str]
    start_line: int


class _Finding(TypedDict):
    rule_id: str
    attributes: dict[str, str]
    location: _Location


class _Report(TypedDict):
    findings: list[_Finding] | None


def _scan(folder: Path, *what: str, text: str | None = None) -> list[_Finding]:
    with tempfile.TemporaryDirectory() as reports:
        report_file = Path(reports) / "report.json"
        command = [
            *(tool("betterleaks"), *what, "--silent", "--redact", "--exit-code=0"),
            *("--validate=false", "--analyze=false", "--output", str(report_file)),
        ]
        _ = run(command, folder, text=text, BETTERLEAKS_CONFIG="", BETTERLEAKS_CONFIG_TOML="")
        report = cast("_Report", json.loads(report_file.read_text(encoding="utf-8")))
    return report["findings"] or []


def _scan_files(context: Context) -> list[_Finding]:
    """Scan exactly the files of this run. An ignored file, such as a local .env, is left alone."""
    if context.staged:
        return _scan(context.tree.root, "fs", ".", "--no-allow-signatures")
    with tempfile.TemporaryDirectory() as copy:
        for path in context.tree.files:
            target = Path(copy) / path
            target.parent.mkdir(parents=True, exist_ok=True)
            _ = shutil.copyfile(context.tree.root / path, target)
        return _scan(Path(copy), "fs", ".", "--no-allow-signatures")


def check_text(folder: Path, text: str, place: str) -> Iterator[Problem]:
    """Check the message of a commit."""
    for finding in _scan(folder, "stdin", text=text):
        yield Problem(place, 0, RULE, f"The message holds a secret ({finding['rule_id']}). Take it out, and change it.")


def check(context: Context) -> Iterator[Problem]:
    """Check the files, and every version and message that a push would publish."""
    for finding in _scan_files(context):
        path = Path(finding["location"].get("path", "")).as_posix()
        text = f"This is a secret ({finding['rule_id']}). Take it out. If it was ever shared, change it too."
        yield Problem(path, finding["location"]["start_line"], RULE, text)
    if context.staged or not has_commits(context.repository):
        return
    for finding in _scan(context.repository, "git", ".", "--allow-signature", EXCEPTION):
        path = finding["location"].get("path", "")
        text = f"This commit adds a secret ({finding['rule_id']}) in {path}. Change it, and make the commit again."
        yield Problem(f"commit {finding['attributes']['git.sha'][:10]}", 0, RULE, text)
    messages = "\n".join(commit.message for commit in context.commits)
    yield from check_text(context.repository, messages, "commit messages")
