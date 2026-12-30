"""The form of CHANGELOG.md: a section for each version that the owner could take, and in it the lines by their kind.

Older sections move to files in changelog/, so that no file grows too long.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass, field

FOLDER = "projects/ror-missions"
CHANGELOG = f"{FOLDER}/CHANGELOG.md"
OLDER = f"{FOLDER}/changelog"
UNRELEASED = "Unreleased"
KINDS = ("Added", "Changed", "Fixed", "Removed")
_HEADING = re.compile(rf"## ({UNRELEASED}|(\d+) - \d{{4}}-\d\d-\d\d)")


@dataclass(frozen=True)
class Section:
    title: str
    number: int | None  # None is what has no version yet.
    kinds: dict[str, list[str]] = field(default_factory=dict[str, list[str]])


def sections(text: str) -> list[Section]:
    """Read the sections. What stands above the first one is about the file, and no change."""
    found: list[Section] = []
    kind = ""
    for line in text.splitlines():
        if heading := _HEADING.fullmatch(line):
            title, number = heading.groups()
            found.append(Section(title, int(number) if number else None))
            kind = ""
        elif line.startswith("### "):
            kind = line.removeprefix("### ")
        elif line.startswith("- ") and found and kind:
            found[-1].kinds.setdefault(kind, []).append(line)
    return found


def newest_first(found: Iterable[Section]) -> list[Section]:
    return sorted(found, key=lambda each: (each.number is None, each.number or 0), reverse=True)
