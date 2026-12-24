"""The only module that opens and saves files with AoE2ScenarioParser. It turns what a file holds into plain values."""

import contextlib
import io
from dataclasses import dataclass
from pathlib import Path
from typing import cast, override

from AoE2ScenarioParser import settings  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.helper.incremental_generator import IncrementalGenerator  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.objects.data_objects.trigger import Trigger  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.scenarios.aoe2_de_scenario import AoE2DEScenario  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.sections.aoe2_file_section import AoE2FileSection  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.sections.retrievers.retriever import Retriever  # pyright: ignore[reportMissingTypeStubs] it has none

settings.PRINT_STATUS_UPDATES = False
settings.NOTIFY_UNKNOWN_BYTES = False
settings.SHOW_VARIANT_WARNINGS = False
settings.SHOW_SCENARIO_VERSION_WARNINGS = False
settings.ENABLE_XS_CHECK_INTEGRATION = False

type Value = int | float | str | bytes | list[Value] | dict[str, Value] | None
type Fields = dict[str, Value]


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
    """Open a scenario file."""
    with contextlib.redirect_stdout(io.StringIO()):
        return Scenario.from_file(str(path))


def saved(scenario: Scenario, path: Path) -> None:
    """Save a scenario in a file."""
    with contextlib.redirect_stdout(io.StringIO()):
        scenario.write_to_file(str(path))


class _LoadedError(Exception):
    """Carries a scenario out of the library, before the library builds its own objects from it."""

    def __init__(self, scenario: AoE2DEScenario) -> None:
        super().__init__()
        self.scenario: AoE2DEScenario = scenario


class _OnlyRead(Scenario):
    @override
    def _load_content_sections(self, raw_file_igenerator: IncrementalGenerator) -> None:
        super()._load_content_sections(raw_file_igenerator)
        raise _LoadedError(self)


@dataclass(frozen=True)
class Stored:
    """What a file holds, without the objects that the library makes of it."""

    version: str
    sections: dict[str, AoE2FileSection]


def stored_in(path: Path) -> Stored:
    """Read a file without building the objects of the library.

    Building them for an older version changes the library: after it, no other file opens in the same run.
    """
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            _ = _OnlyRead.from_file(str(path))
    except _LoadedError as loaded:
        return Stored(loaded.scenario.scenario_version, loaded.scenario.sections)
    raise AssertionError("The library read a file without its sections. Its version is not the one that we know.")


def new_trigger(scenario: Scenario, name: str) -> Trigger:
    """Add an empty trigger, which starts by itself and runs once."""
    return scenario.trigger_manager.add_trigger(name)  # pyright: ignore[reportUnknownMemberType] an untyped option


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


def contents(stored: Stored) -> dict[str, Fields]:
    """Return everything that a file holds: the fields of each section."""
    return {name: fields_of(section) for name, section in stored.sections.items()}
