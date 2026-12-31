"""The command `uv run check`."""

import argparse
import io
import os
import sys
import tempfile
import time
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path

from checks import accepted_commits, commits, exceptions, findings, node, private, secrets
from checks.commands import ToolFailedError, git, run
from checks.context import Check, Context
from checks.history import has_commits, read_pending
from checks.problem import Problem
from checks.registry import CHECKS, OPTIONS
from checks.take import set_up_take
from checks.tree import decode, staged_tree, working_tree

HOOKS = "checks/hooks"


def run_checks(context: Context, checks: Iterable[Check], say: Callable[[str], None]) -> list[Problem]:
    """Run some checks, and take away what a good exception covers."""
    problems: list[Problem] = []
    for check in checks:
        start = time.monotonic()
        found = list(check.run(context))
        say(f"{check.name}: {len(found)} found, {time.monotonic() - start:.1f} s")
        problems += found
    return sorted(set(exceptions.apply(problems, context.tree, report_unused=not context.staged)))


def _claims() -> dict[str, frozenset[str]]:
    return {check.name: check.rules for check in CHECKS}


def check_everything(repository: Path, say: Callable[[str], None]) -> list[Problem]:
    """Run every check on the working folder and the commits."""
    context = Context(repository, working_tree(repository), claims=_claims())
    return sorted(accepted_commits.apply(run_checks(context, CHECKS, say), context.commits))


def check_staged(repository: Path, say: Callable[[str], None]) -> list[Problem]:
    """Run the quick checks on exactly what is staged."""
    with tempfile.TemporaryDirectory() as folder:
        tree = staged_tree(repository, Path(folder))
        context = Context(repository, tree, staged=True, claims=_claims())
        return run_checks(context, [check for check in CHECKS if check.quick], say)


def check_message(repository: Path, file: Path) -> list[Problem]:
    """Check a message before git makes the commit."""
    message = (decode(file.read_bytes()) or "").strip()
    if os.environ.get("GIT_EDITOR") != ":":
        # With an editor, git takes the lines with # out after this hook. Without one (-m) it keeps them, and says
        # so to the hook with this value.
        message = message.partition("# ------------------------ >8")[0]
        message = git(repository, "stripspace", "--strip-comments", text=message).strip()
    place = "commit message"
    merge = Path(git(repository, "rev-parse", "--git-path", "MERGE_HEAD").strip())
    again = has_commits(repository) and _is_same_commit_again(repository, message)
    is_merge = (repository / merge).exists() or (again and _is_a_merge(repository))
    problems = list(commits.check_message(message, place, merge=is_merge))
    if not is_merge:
        changes = read_pending(repository, staged=True)
        if again:
            changes += commits.changes_of(repository, "HEAD")
        problems += commits.check_fix(message, changes, place)
    people = [git(repository, "var", f"GIT_{who}_IDENT") for who in ("AUTHOR", "COMMITTER")]
    problems += private.check_emails(tuple(people), place)
    problems += private.check_text(message, place)
    problems += secrets.check_text(repository, message, place)
    return sorted(set(problems))


def _is_same_commit_again(repository: Path, message: str) -> bool:
    """Guess that this is `git commit --amend`: git does not tell a hook, but the first line stays the same."""
    return git(repository, "log", "-1", "--format=%s").strip() == message.partition("\n")[0]


def _is_a_merge(repository: Path) -> bool:
    """Say whether the last commit has more than one parent."""
    return len(git(repository, "log", "-1", "--format=%P").split()) > 1


def format_scripts(repository: Path) -> None:
    """Put TypeScript and CSS in our format. Python has `uv run ruff format`."""
    _ = run(node.command(repository, "@biomejs/biome/bin/biome", "format", "--write", "."), repository, fine=(0, 1))


def set_up(repository: Path) -> None:
    """Let git use the hooks that are in the repository. This changes only this copy."""
    _ = git(repository, "config", "--local", "core.hooksPath", HOOKS)


class _Options(argparse.Namespace):
    staged: bool = False
    message: str = ""
    setup: bool = False
    recheck: bool = False
    format: bool = False


def _options(given: Sequence[str] | None) -> _Options:
    parser = argparse.ArgumentParser(prog="check", description="Run every check. Without options this decides.")
    one_of = parser.add_mutually_exclusive_group()
    for option, text in OPTIONS.items():
        if option == "--message":
            _ = one_of.add_argument(option, metavar="FILE", help=text)
        else:
            _ = one_of.add_argument(option, action="store_true", help=text)
    return parser.parse_args(given, namespace=_Options())


def main(given: Sequence[str] | None = None) -> int:
    """Run the command and return 0 when nothing is wrong, 1 for problems, and 2 when a check could not run."""
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    options = _options(given)
    start = time.monotonic()
    try:
        repository = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").strip())
        if options.setup:
            set_up(repository)
            print("The commit hooks are set up in this copy.")
            taken = set_up_take(repository)
            if taken:
                print(taken)
            return 0
        if options.format:
            format_scripts(repository)
            return 0
        if options.recheck:
            print("\n".join(findings.to_recheck(working_tree(repository))) or "No finding needs a recheck.")
            return 0
        if options.message:
            problems = check_message(repository, Path(options.message))
        elif options.staged:
            problems = check_staged(repository, lambda _: None)
        else:
            problems = check_everything(repository, print)
    except ToolFailedError as error:
        print(f"A check could not run, so nothing is decided.\n{error}")
        return 2
    for problem in problems:
        print(problem)
    print(f"{len(problems)} problems, {time.monotonic() - start:.1f} s")
    return 1 if problems else 0
