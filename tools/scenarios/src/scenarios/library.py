"""The only module that opens and saves files with AoE2ScenarioParser. It turns what a file holds into plain values."""

import contextlib
import io
import struct
import zlib
from collections.abc import Generator
from dataclasses import dataclass
from pathlib import Path
from typing import cast, override

from AoE2ScenarioParser import settings  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.exceptions.asp_exceptions import AoE2ScenarioParserError  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.helper.incremental_generator import IncrementalGenerator  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.objects.data_objects.trigger import (  # pyright: ignore[reportMissingTypeStubs] it has none
    Trigger as LibraryTrigger,
)
from AoE2ScenarioParser.scenarios.aoe2_de_scenario import AoE2DEScenario  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.sections.aoe2_file_section import AoE2FileSection  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.sections.retrievers.retriever import Retriever  # pyright: ignore[reportMissingTypeStubs] it has none

settings.PRINT_STATUS_UPDATES = False
settings.NOTIFY_UNKNOWN_BYTES = False
settings.SHOW_VARIANT_WARNINGS = False
settings.SHOW_SCENARIO_VERSION_WARNINGS = False
settings.ENABLE_XS_CHECK_INTEGRATION = False

# The places of what no field covers.
AFTER_THE_FIELDS = "(after the last field)"
AFTER_THE_PACKED_PART = "(after the packed part)"

FOREVER = 1_000_000  # Seconds of the game, about 12 days.
# The kinds of condition that ask how many objects a player has.
OWN_OBJECTS, OWN_FEWER_OBJECTS = int(ConditionId.OWN_OBJECTS), int(ConditionId.OWN_FEWER_OBJECTS)

type Trigger = LibraryTrigger
type Value = int | float | str | bytes | list[Value] | dict[str, Value] | None
type Fields = dict[str, Value]

# What the library raises for a file that is damaged, or that is no scenario.
_WRONG_FILE = (AoE2ScenarioParserError, OSError, ValueError, zlib.error, struct.error)


class UnreadableError(Exception):
    """The library cannot read this file. The message holds nothing from inside the file."""


@contextlib.contextmanager
def _reading(path: Path) -> Generator[None]:
    """Keep the library quiet, and turn its errors about the file into one of ours."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            yield
    except _WRONG_FILE as problem:
        raise UnreadableError(f"The library cannot read {path} ({type(problem).__name__}).") from problem


class RefusedError(Exception):
    """A trigger says something that the game does not do as it is written."""


class Scenario(AoE2DEScenario):
    """A scenario of AoE2 DE, as the library holds it."""

    @override
    def write_error_file(self, *_args: object, **_options: object) -> None:
        """Write nothing. The library would leave a copy of an unreadable file, with any AI in it, in this folder."""


def blank() -> Scenario:
    """Return the empty scenario of the library. Keep it in a name: the library forgets one that nobody holds."""
    with contextlib.redirect_stdout(io.StringIO()):
        return Scenario.from_default()  # pyright: ignore[reportUnknownMemberType] an untyped option


def opened(path: Path) -> Scenario:
    """Open a scenario file.

    Raises:
        UnreadableError: the library cannot read it.
    """
    with _reading(path):
        return Scenario.from_file(str(path))


def saved(scenario: Scenario, path: Path) -> None:
    """Save a scenario in a file.

    Raises:
        RefusedError: a trigger says "own fewer" with the flag "inverted", which the game does not heed (F-0050).
    """
    for trigger in scenario.trigger_manager.triggers:
        for condition in trigger.conditions:
            if condition.condition_type == OWN_FEWER_OBJECTS and condition.inverted == 1:
                raise RefusedError(f"{trigger.name}: write own objects in place of own fewer with the flag (F-0050).")
    with contextlib.redirect_stdout(io.StringIO()):
        scenario.write_to_file(str(path))


@dataclass(frozen=True)
class Leaf:
    """One stored value, with its bytes in the file. Two files can hold the same value with other bytes."""

    value: Value
    raw: bytes


type Node = Leaf | list[Node] | dict[str, Node]


@dataclass(frozen=True)
class Stored:
    """What a file holds, without the objects that the library makes of it.

    `tree` has every field, and what stands after the last one. `content` is all of it, unpacked.
    """

    version: str
    sections: dict[str, AoE2FileSection]
    tree: dict[str, Node]
    content: bytes


class _LoadedError(Exception):
    """Carries what was read out of the library, before the library builds its own objects from it."""

    def __init__(self, scenario: AoE2DEScenario, header: bytes, packed: bytes) -> None:
        super().__init__()
        self.scenario: AoE2DEScenario = scenario
        self.header: bytes = header
        self.packed: bytes = packed


class _OnlyRead(Scenario):
    @override
    def _load_content_sections(self, raw_file_igenerator: IncrementalGenerator) -> None:
        whole, start = raw_file_igenerator.file_content, raw_file_igenerator.progress
        super()._load_content_sections(raw_file_igenerator)
        raise _LoadedError(self, whole[:start], whole[start:])


def stored_in(path: Path) -> Stored:
    """Read a file without building the objects of the library.

    Building them for an older version changes the library: after it, no other file opens in the same run.

    Raises:
        UnreadableError: the library cannot read it.
    """
    try:
        with _reading(path):
            _ = _OnlyRead.from_file(str(path))
    except _LoadedError as loaded:
        return _stored(loaded)
    raise AssertionError("The library read a file without its sections. Its version is not the one that we know.")


def _stored(loaded: _LoadedError) -> Stored:
    unpacker = zlib.decompressobj(-zlib.MAX_WBITS)
    content = loaded.header + unpacker.decompress(loaded.packed)
    source = io.BytesIO(content)
    sections = loaded.scenario.sections
    tree: dict[str, Node] = {}
    for name, section in sections.items():
        tree[name] = _tree(section, source)
    tree[AFTER_THE_FIELDS] = Leaf(None, source.read())
    tree[AFTER_THE_PACKED_PART] = Leaf(None, unpacker.unused_data)
    return Stored(loaded.scenario.scenario_version, sections, tree, content)


def _tree(section: AoE2FileSection, source: io.BytesIO) -> dict[str, Node]:
    """Return the fields of a section, each with its bytes. The fields stand in the file in the same order."""
    found: dict[str, Node] = {}
    for name, part in parts(section).items():
        stored = cast("object", part.data)
        items = cast("list[object]", stored) if isinstance(stored, list) else [stored]
        nodes: list[Node] = [
            _tree(item, source) if isinstance(item, AoE2FileSection) else Leaf(plain(item), _bytes(part, source))
            for item in items
        ]
        bare = not isinstance(stored, list | AoE2FileSection)
        found[name] = nodes[0] if bare else nodes
    return found


def _bytes(part: Retriever, source: io.BytesIO) -> bytes:
    """Take the bytes of one value. A text has its length in front."""
    kind, length = cast("tuple[str, int]", part.datatype.type_and_length)
    first = source.read(length)
    return first + source.read(max(0, int.from_bytes(first, "little", signed=True))) if kind == "str" else first


def new_trigger(scenario: Scenario, name: str) -> Trigger:
    """Add an empty trigger, which starts by itself and runs once."""
    return scenario.trigger_manager.add_trigger(name)  # pyright: ignore[reportUnknownMemberType] an untyped option


def new_line(scenario: Scenario, text: str) -> None:
    """Show a line on the screen, from the start to the end.

    In Return of Rome, `<Relics Captured, 1>` in it showed resource 7 of player 1. A variable of the triggers stayed as
    it was typed (fact 149 in research/old-findings.md).
    """
    line = scenario.trigger_manager.add_trigger(  # pyright: ignore[reportUnknownMemberType] an untyped option
        text, display_as_objective=True, display_on_screen=True, description=text, short_description=text
    )
    _ = line.new_condition.timer(timer=FOREVER)  # Without a condition it would be done at once.


def parts(section: AoE2FileSection) -> dict[str, Retriever]:
    """Return the fields of a section or a structure, in the order of the file."""
    return section.retriever_map


def only_structure(section: AoE2FileSection, name: str) -> AoE2FileSection:
    """Return the one structure in a field. The library keeps it bare or in a list."""
    stored = cast("AoE2FileSection | list[AoE2FileSection]", parts(section)[name].data)
    (only,) = stored if isinstance(stored, list) else (stored,)
    return only


def plain(stored: object) -> Value:
    """Turn a stored value into plain values. A structure becomes a dict, and always stands in a list."""
    if isinstance(stored, AoE2FileSection):
        return [fields_of(stored)]
    if isinstance(stored, list):
        items = cast("list[object]", stored)
        return [fields_of(item) if isinstance(item, AoE2FileSection) else plain(item) for item in items]
    return cast("Value", stored)


def fields_of(section: AoE2FileSection) -> Fields:
    """Return every field of a section or a structure, also those that the library has no use for."""
    return {name: plain(cast("object", part.data)) for name, part in parts(section).items()}
