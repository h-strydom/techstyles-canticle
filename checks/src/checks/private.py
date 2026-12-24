"""COM-7: addresses and paths that say where or who somebody is. Names need a reviewer."""

import re
from collections.abc import Iterator

from checks.commands import git
from checks.context import Context
from checks.problem import Problem
from checks.settings import BORROWED_FILE

RULE = "COM-7"
EXCEPTION = "check: allow COM-7"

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
        r"(?<![\w.])/(?:home|Users|mnt|media|volume\d+)/\w",
        r"\b[a-z]:[\\/]+Users[\\/]+\w",
        r"(?<![\\\w])\\\\[a-z][\w.-]{2,}\\[a-z]",
    ),
    "a private link": (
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
    if any(not _is_public(email) for email in EMAIL.finditer(line)):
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


def _added_lines(context: Context) -> Iterator[tuple[str, str, str]]:
    """Give commit, file and text of each line that a commit added."""
    log = git(
        context.repository,
        "log",
        "-p",
        "--cc",
        "--unified=0",
        "--no-color",
        "--no-ext-diff",
        "--format=%x1e%h",
    )
    for record in log.split("\x1e")[1:]:
        commit, _, patch = record.partition("\n")
        path = ""
        for line in patch.splitlines():
            if line.startswith("+++ "):
                path = line.removeprefix("+++ ").removeprefix("b/").strip('"')
            elif line.lstrip(" ").startswith("+"):
                yield commit, path, line.lstrip("+ ")


def check(context: Context) -> Iterator[Problem]:
    """Check the files, and everything that a push would publish with them: old versions, messages and authors."""
    for path, text in context.tree.ours():
        for number, line in enumerate(text.splitlines(), start=1):
            for kind in private_details(line):
                yield Problem(path, number, RULE, f"This is {kind}. The repository is public: take it out.")
    if context.staged:
        return
    for commit in context.commits:
        yield from check_text(commit.message, commit.name)
        yield from check_emails(commit.emails, commit.name)
    for commit, path, line in _added_lines(context):
        if BORROWED_FILE.match(path) or EXCEPTION in line:
            continue
        for kind in private_details(line):
            text = f"This commit adds {kind} in {path}, and a push would publish it. Make the commit again without it."
            yield Problem(f"commit {commit}", 0, RULE, text)
