"""Reading a record in research/: a title, lines such as `- Status: current`, and parts under headings."""

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

LINE = re.compile(r"^- (?P<name>[A-Z][\w ]*): *(?P<value>.*)$", re.MULTILINE)
# A title or a part that still has the text of the form.
OPEN = re.compile(r"^(?:# [^:\n]*:|## .*\n)\s*(?:\.\.\.|\u2026)", re.MULTILINE)
# The target of a link inside the repository. It may follow a file that moved.
TARGET = re.compile(r"\]\((?![a-z]+:)[^)]*\)")
LINK = r".*\]\(\S+\).*"


@dataclass(frozen=True)
class Field:
    """One line of a form: its name, the rule that asks for it, its pattern, and that pattern in words."""

    name: str
    rule: str
    pattern: str
    words: str


def values(text: str) -> dict[str, str]:
    """Return the lines above the first part."""
    return {match["name"]: match["value"].strip() for match in LINE.finditer(text.partition("\n## ")[0])}


def part(text: str, title: str) -> str:
    """Return what stands under a heading."""
    return f"\n{text}".partition(f"\n## {title}\n")[2].partition("\n## ")[0].strip()


def wrong_lines(text: str, fields: Sequence[Field]) -> Iterator[tuple[str, str]]:
    """Give the rule and the correction for each line that is missing, double or not filled in."""
    names = [match["name"] for match in LINE.finditer(text.partition("\n## ")[0])]
    found = values(text)
    for field in fields:
        value = found.get(field.name, "")
        if (
            names.count(field.name) != 1
            or value.startswith(("...", "\u2026"))
            or not re.fullmatch(field.pattern, value)
        ):
            yield field.rule, f"Write one line `- {field.name}: ...` with {field.words}."


def is_open(text: str) -> bool:
    """Say whether something is not filled in."""
    return bool(OPEN.search(text))


def without(text: str, *names: str) -> str:
    """Return a record without some lines and without the targets of its links, to compare the rest."""
    head, heading, parts = TARGET.sub("]", text).partition("\n## ")
    return LINE.sub(lambda line: "" if line["name"] in names else line[0], head) + heading + parts


def split_list(text: str, title: str) -> tuple[str, set[str]]:
    """Split off the last part, which may only grow: the text before it, and its lines."""
    fixed, _, added = f"{text}\n".partition(f"\n## {title}\n")
    return fixed.strip(), set(filter(None, map(str.strip, added.splitlines())))


def has_part(text: str, title: str) -> bool:
    """Say whether a heading exists."""
    return f"\n## {title}\n" in f"{text}\n"
