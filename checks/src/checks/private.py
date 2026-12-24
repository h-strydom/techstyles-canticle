"""COM-7: addresses and paths that say where or who somebody is. Names need a reviewer."""

import re
from collections.abc import Iterator

from checks.commands import git
from checks.context import Context
from checks.exceptions import is_excepted
from checks.history import Commit
from checks.problem import Problem
from checks.settings import BORROWED_FILE
from checks.tree import decode

RULE = "COM-7"
# An invented address or path may stand in an example. A link has no exception.
EXCEPTION = "COM-7/details"
LINK = "a private link"
PERSONAL = "users|home|personal|private|documents|my documents|desktop|downloads|pictures|photos|onedrive"

EMAIL = re.compile(r"(?P<user>[\w.+-]+)@(?P<domain>(?:[\w-]+\.)+[A-Za-z]{2,})")
PUBLIC_DOMAIN = re.compile(r"(.*\.)?(invalid|example|example\.(com|org|net)|users\.noreply\.github\.com)")
PUBLIC_ADDRESS = frozenset({"noreply@anthropic.com", "noreply@github.com", "git@github.com"})

NUMBER = r"\d{1,3}"
PATTERNS = {
    "a home network address": (
        rf"(?<![\d.])(?:10\.{NUMBER}|192\.168|169\.254|172\.(?:1[6-9]|2\d|3[01]))\.{NUMBER}\.{NUMBER}(?!\.?\d)",
        rf"(?<![\d.])100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.{NUMBER}\.{NUMBER}(?!\.?\d)",
        r"\b(?:f[cd][0-9a-f]{2}|fe80):[0-9a-f:]*:[0-9a-f]{1,4}\b",
        r"\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b",
    ),
    "a private path": (
        r"(?<![\w.])(?:/var|/run|/cygdrive)?(?:/[a-z])?/(?:home|Users|mnt|media|volume\d+)/\w",
        rf"\b[a-z]:[\\/]+(?:[^\\/\s]+[\\/]+)*(?:{PERSONAL})[\\/]+\w",
        r"(?<![\\\w])\\\\[a-z][\w.-]{2,}\\[a-z]",
    ),
    LINK: (
        r"\bclaude\.ai/code\b",
        r"^\s*Claude-Session\s*:",
        r"\b[a-z][a-z+]*://[^\s/@]*@[^\s/]",
        r"\b[a-z][a-z+]*://[^\s/:]+\.(?:local|lan|home|internal|home\.arpa)\b",
    ),
}
FORMS = [(kind, re.compile(form, re.IGNORECASE)) for kind, forms in PATTERNS.items() for form in forms]


def _is_public(email: re.Match[str]) -> bool:
    return email.group(0).lower() in PUBLIC_ADDRESS or bool(PUBLIC_DOMAIN.fullmatch(email["domain"].lower()))


def private_details(line: str) -> Iterator[str]:
    """Name each kind of private detail in a line, without repeating the detail."""
    # The search for an address is slow on long lines, such as those of matches.
    if "@" in line and any(not _is_public(email) for email in EMAIL.finditer(line)):
        yield "an email address"
    for kind, form in FORMS:
        if form.search(line):
            yield kind


def check_text(text: str, place: str) -> Iterator[Problem]:
    """Check the message of a commit."""
    for line in text.splitlines():
        for kind in private_details(line):
            yield Problem(place, 0, RULE, f"The message holds {kind}. The repository is public: take it out.")


def check_emails(emails: tuple[str, ...], place: str) -> Iterator[Problem]:
    """Check the author line of a commit."""
    if any(kind for email in emails for kind in private_details(email)):
        text = "The author line shows a real address. Set user.email to your GitHub noreply address."
        yield Problem(place, 0, RULE, text)


def _old_lines(context: Context) -> Iterator[tuple[Commit, str, str]]:
    """Give each line that a file ever had, once, with the commit that brought it."""
    seen: set[tuple[str, str]] = set()
    for commit, path, data in context.versions:
        if BORROWED_FILE.match(path):
            continue
        for line in (decode(data) or "").splitlines():
            if (path, line) not in seen:
                seen.add((path, line))
                yield commit, path, line


def _check_history(context: Context) -> Iterator[Problem]:
    """Check everything else that a push would publish: old versions, names, messages, authors and the branch."""
    for kind in private_details(git(context.repository, "branch", "--show-current").strip()):
        yield Problem("branch", 0, RULE, f"The branch name holds {kind}. Rename it: git branch --move new-name")
    for commit in context.commits:
        yield from check_text(commit.message, commit.name)
        yield from check_emails(commit.emails, commit.name)
        for change in commit.changes:
            for kind in private_details(change.path):
                yield Problem(commit.name, 0, RULE, f"A file name in this commit holds {kind}.")
    for commit, path, line in _old_lines(context):
        for kind in private_details(line):
            if kind != LINK and is_excepted(line, EXCEPTION):
                continue
            text = f"This commit adds {kind} in {path}, and a push would publish it. Make the commit again without it."
            yield Problem(commit.name, 0, RULE, text)


def check(context: Context) -> Iterator[Problem]:
    """Check the names and the text of the files, and in the full run everything that is committed."""
    for path in context.tree.files:
        for kind in private_details(path):
            yield Problem(path, 0, RULE, f"The name of this file holds {kind}. Rename it.")
    for path, text in context.tree.ours():
        if path in context.settled:
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            for kind in private_details(line):
                wrong = f"This is {kind}. The repository is public: take it out."
                yield Problem(path, number, RULE, wrong, exception="" if kind == LINK else EXCEPTION)
    if not context.staged:
        yield from _check_history(context)
