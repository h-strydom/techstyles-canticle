"""Counts what the makers write in the texts of an installed game: tags, breaks, lists and lengths.

It prints numbers, tags and names of fields, and no text of the game. A scenario also holds AI files, which it never
looks at (standards/opponents.md, OPP-2). It makes the numbers of finding F-0042.
"""

import json
import re
import struct
import tempfile
from collections import Counter, defaultdict
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast

from ror_missions.cursor import Cursor, UnreadableError
from scenarios.library import Leaf, Node, stored_in
from scenarios.library import UnreadableError as UnreadableScenarioError

STRINGS = Path("resources", "en", "strings", "key-value")
ROME = Path("modes", "Pompeii")
ROME_STRINGS = ROME / STRINGS / "key-value-pompeii-strings-utf8.txt"
SLIDES = Path("resources", "_common", "campaign")
LINE = re.compile(r'^([A-Z0-9_]+)\s+"(.*)"\s*(//.*)?$')
TAG = re.compile(r"<([^<>\n]{1,40})>")
COLOURS = ("blue", "red", "green", "yellow", "orange", "purple", "aqua", "grey", "default")
UNIT_PAGES = ("b", "i", "cost", "hp", "attack", "armor", "piercearmor", "range", "garrison")
KNOWN = frozenset({*COLOURS, *UNIT_PAGES})
ASCII_END = 0x7F
LISTS = {"+ lines": r"\+ ", "- lines": "- ", "dot lines": "[•·]", "numbered lines": r"\d{1,2}\. "}
MESSAGES = ("instructions", "hints", "victory", "loss", "history", "scouts")
EFFECTS = {
    3: "chat of a trigger",
    20: "message of a trigger",
    26: "name of an object",
    37: "timer of a trigger",
    44: "description of an object",
    45: "name of a player",
    66: "description of a technology",
}
MISSION = re.compile(r"//\s*(Sargon|Pyrrhus|Trajan) \d")
# The kind of a line of Return of Rome, by its form, without its tags. The first that fits counts.
FORMS = (
    ("hints", r"1\. .*\\n"),
    ("scouts", "Your scouts report"),
    ("objective, both forms", r"[+\-] "),
    ("message with a speaker", r"[^:\\]{2,40}: "),
    ("banner", "[\u2013\u2014] "),
)

type Found = Iterator[tuple[str, str]]  # A kind of text, and a text of that kind.
type Value = str | int | float | bool | list["Value"] | dict[str, "Value"] | None


def marks(text: str) -> tuple[set[str], int]:
    """Say which tags, lists and letters a text has, and how many lines. A variable is one mark, whatever its name."""
    lines = text.replace("\\n", "\n").splitlines()
    tags = (found[1] for found in TAG.finditer(text))
    found = {f"<{name}>" if name.lower() in KNOWN else "variable" for name in tags}
    found |= {name for name, start in LISTS.items() if any(re.match(rf"\s*{start}", line) for line in lines)}
    found |= {"line breaks"} if len(lines) > 1 else set()
    found |= {"%d or %s"} if re.search(r"%\d*\$?[sd]", text) else set()
    found |= {f"U+{ord(letter):04X}" for letter in text if ord(letter) > ASCII_END}
    return found, len(lines)


@dataclass
class Tally:
    """The different texts of one kind, and what is in them."""

    seen: set[str] = field(default_factory=set)
    found: Counter[str] = field(default_factory=Counter)
    longest: int = 0
    lines: int = 0

    def add(self, text: str) -> None:
        if not text.strip() or text in self.seen:
            return
        self.seen.add(text)
        found, lines = marks(text)
        self.found.update(found)
        self.longest = max(self.longest, len(text.replace("\\n", "\n")))
        self.lines = max(self.lines, lines)


def strings(paths: list[Path]) -> dict[str, str]:
    """Read files of strings into one table."""
    table: dict[str, str] = {}
    for path in paths:
        for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            if found := LINE.match(line):
                table[found[1]] = found[2].replace('\\"', '"')
    return table


def _json(path: Path) -> Value:
    """Read a slide file. Some of the game have zeros in front of numbers, a comma in one, or commas too many."""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    text = re.sub(r",(\s*[\]}])", r"\1", re.sub(r"(?m)^\s*//.*$", "", text))
    text = re.sub(r"(:\s*\d+),(\d+)", r"\1.\2", re.sub(r"(:\s*)0+(?=\d)", r"\1", text))
    return cast("Value", json.loads(text))


def _shows(value: Value, when: str = "") -> Iterator[tuple[str, list[Value]]]:
    """Find every list of slides, and say whether it stands before or after a mission."""
    if isinstance(value, dict):
        if isinstance(found := value.get("Slides"), list):
            yield when, found
        for name, below in value.items():
            yield from _shows(below, name if name.endswith("Sequence") else when)
    elif isinstance(value, list):
        for below in value:
            yield from _shows(below, when)


def _slides(folder: Path, table: Mapping[str, str], fields: Counter[str]) -> Found:
    for path in sorted(folder.glob("*.json")):
        if path.name.endswith("_layout.json"):
            continue
        try:
            read = _json(path)
        except json.JSONDecodeError:
            fields["slide files that could not be read"] += 1
            continue
        for when, shows in _shows(read):
            fields[f"sequences of {len(shows):02} slides"] += 1
            kind = "slide after a mission" if "Outro" in when else "slide before a mission"
            for one in (each for each in shows if isinstance(each, dict)):
                fields.update(f"field {name}" for name in one)
                reference = str(one.get("String", ""))
                yield kind, table.get(reference, "" if reference.isdigit() else reference)


def _packed(path: Path) -> Iterator[bytes]:
    """Give the scenarios of an open campaign file."""
    content = path.read_bytes()
    cursor = Cursor(content)
    cursor.expect(b"2.00", "campaign")
    cursor.skip(4 * cursor.number("I") + 256)
    for _ in range(cursor.number("I")):
        size, start = cursor.numbers("I", 2)
        for _ in range(2):
            cursor.skip(2)
            cursor.skip(cursor.number("H"))
        yield content[start : start + size]


def _value(node: Node | None) -> object:
    return node.value if isinstance(node, Leaf) else None


def _resolved(table: Mapping[str, str], number: Node | None, inline: Node | None) -> str:
    text = _value(inline)
    return table.get(str(_value(number))) or (text.rstrip("\0") if isinstance(text, str) else "")


def _objective(trigger: Mapping[str, Node], long: str, short: str, set_to: Counter[str]) -> None:
    """Count what an objective sets: its flags, its marks, and what completes it."""
    set_to["objectives"] += 1
    for name in ("enabled", "looping", "make_header", "display_on_screen", "mute_objectives"):
        set_to[f"objective: {name}"] += bool(_value(trigger.get(name)))
    set_to["objective: with an order"] += bool(_value(trigger.get("objective_description_order")))
    set_to["objective: with a short description"] += bool(short.strip("\0 "))
    for mark in ("+ ", "- "):
        set_to[f"objective: starts {mark.strip()}"] += long.lstrip().startswith(mark) or short.lstrip().startswith(mark)
    for part, kind in (("condition_data", "condition_type"), ("effect_data", "effect_type")):
        entries = trigger.get(part)
        kinds = {
            str(_value(entry.get(kind)))
            for entry in (entries if isinstance(entries, list) else [])
            if isinstance(entry, dict)
        }
        set_to[f"objective: without {part}"] += not kinds
        set_to.update(f"objective: {kind} {each}" for each in kinds)


def _triggers(table: Mapping[str, str], triggers: Node, set_to: Counter[str]) -> Found:
    data = triggers.get("trigger_data") if isinstance(triggers, dict) else None
    for trigger in data if isinstance(data, list) else []:
        if not isinstance(trigger, dict):
            continue
        if _value(trigger.get("display_as_objective")):
            long = _resolved(table, trigger.get("description_string_table_id"), trigger.get("trigger_description"))
            short = _resolved(table, trigger.get("short_description_string_table_id"), trigger.get("short_description"))
            yield "objective in the panel", long
            yield "objective, short", short
            _objective(trigger, long, short, set_to)
        effects = trigger.get("effect_data")
        for effect in effects if isinstance(effects, list) else []:
            if isinstance(effect, dict) and isinstance(kind := _value(effect.get("effect_type")), int):
                text = _resolved(table, effect.get("string_id"), effect.get("message"))
                yield EFFECTS.get(kind, f"effect {kind}"), text


def _scenario(table: Mapping[str, str], path: Path, set_to: Counter[str]) -> Found:
    tree = stored_in(path).tree
    messages = tree["Messages"]
    if isinstance(messages, dict):
        for name in MESSAGES:
            yield name, _resolved(table, messages.get(name), messages.get(f"ascii_{name}"))
    yield from _triggers(table, tree["Triggers"], set_to)


def _scenarios(folder: Path, table: Mapping[str, str], read: Counter[str]) -> Found:
    with tempfile.TemporaryDirectory() as work:
        path = Path(work, "one.aoe2scenario")
        for campaign in sorted(folder.glob("*.aoe2campaign")):
            try:
                contents = list(_packed(campaign))
            except (UnreadableError, struct.error):
                read["campaign files that could not be read"] += 1
                continue
            for content in contents:
                _ = path.write_bytes(content)
                try:
                    found = list(_scenario(table, path, read))
                except (UnreadableScenarioError, KeyError):
                    read["scenarios that could not be read"] += 1
                    continue
                read["scenarios read"] += 1
                yield from found


def _by_form(path: Path) -> Found:
    """Sort the lines of the missions of Return of Rome by their form, because its campaign files are locked."""
    mission = False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip().startswith("//"):
            mission = bool(MISSION.match(line.strip())) or (mission and len(line.strip()) <= len("//  "))
        elif mission and (found := LINE.match(line.strip())):
            plain = TAG.sub("", found[2])
            kind = next((name for name, form in FORMS if re.match(form, plain)), "")
            if kind:
                yield kind, found[2]


def _report(game: str, tallies: Mapping[str, Tally]) -> Iterator[str]:
    for kind, tally in sorted(tallies.items()):
        if not tally.seen and kind.startswith("effect "):  # An effect without a text.
            continue
        yield f"{game} | {kind}: {len(tally.seen)} texts, longest {tally.longest}, most lines {tally.lines}"
        yield "    " + ", ".join(f"{name} {count}" for name, count in sorted(tally.found.items()))


def _tallied(found: Found) -> dict[str, Tally]:
    tallies: defaultdict[str, Tally] = defaultdict(Tally)
    for kind, text in found:
        tallies[kind].add(text)
    return tallies


def counts(game: Path) -> Iterator[str]:
    """Give the lines of the report about an installed AoE2 DE.

    Raises:
        UnreadableError: the folder is not one of the game.
    """
    if not (game / ROME_STRINGS).is_file():
        raise UnreadableError(f"There is no {ROME_STRINGS} in {game}. Name the folder of the installed AoE2 DE.")
    table = strings(sorted((game / STRINGS).glob("*.txt")))
    read: Counter[str] = Counter()
    fields: Counter[str] = Counter()
    aoe2 = _tallied(_slides(game / SLIDES, table, fields))
    aoe2 |= _tallied(_scenarios(game / SLIDES, table, read))
    yield from _report("AoE2 DE", aoe2)
    yield from (f"AoE2 DE | {name}: {count}" for name, count in sorted((read + fields).items()))
    rome = table | strings([game / ROME_STRINGS])
    fields = Counter()
    tallies = _tallied(_slides(game / ROME / SLIDES, rome, fields)) | _tallied(_by_form(game / ROME_STRINGS))
    tallies["all of the strings file"] = _tallied(("all", text) for text in strings([game / ROME_STRINGS]).values())[
        "all"
    ]
    yield from _report("Return of Rome", tallies)
    yield from (f"Return of Rome | {name}: {count}" for name, count in sorted(fields.items()))
