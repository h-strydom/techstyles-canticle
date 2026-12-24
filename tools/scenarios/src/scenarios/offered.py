"""Measures what AoE2ScenarioParser offers: every condition, effect and setting, and what it writes by itself."""

import inspect
import math
import tempfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from enum import IntEnum
from importlib.metadata import version
from pathlib import Path
from types import ModuleType
from typing import Protocol, cast

from AoE2ScenarioParser.datasets import conditions, effects  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.objects.data_objects.condition import Condition  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.objects.data_objects.effect import Effect  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.objects.data_objects.trigger import Trigger  # pyright: ignore[reportMissingTypeStubs] it has none

from scenarios.library import (
    Fields,
    UnreadableError,
    blank,
    fields_of,
    new_trigger,
    only_structure,
    parts,
    saved,
    stored_in,
)
from scenarios.records import Json, Record

LIBRARY = f"AoE2ScenarioParser {version('AoE2ScenarioParser')}"
SMALL_MAP = 10
# The library gives these one name each, and the file keeps both in one field.
STORED_AS = {"armour_attack_quantity": "quantity", "armour_attack_class": "quantity"}
# How many fields follow. The same number in every condition, and in every effect.
FIXED = frozenset({"static_value_33", "static_value_83"})
# Parts of the library itself and not of a scenario, and names that it wants nobody to use any more.
INTERNAL = frozenset(
    {
        *("instance_number_history", "hidden_attribute", "new_condition", "new_effect"),
        *("initial_player_view_x", "initial_player_view_y", "ai_script"),
    }
)
# These belong to the tile, player, unit or trigger that `settings` takes as an example. They are no defaults.
OF_THE_EXAMPLE = {
    "tile": frozenset({"i", "x", "y", "xy"}),
    "player": frozenset({"player_id", "color"}),
    "unit": frozenset({"player", "unit_const", "name", "x", "y", "tile", "reference_id"}),
    "trigger": frozenset({"name", "trigger_id"}),
}


class _Support(Protocol):
    since: float


class _Link(Protocol):
    name: str
    support: _Support | None


class _Group(Protocol):
    group: list[_Link]


@dataclass(frozen=True)
class Kind:
    """Where the library keeps what it knows about its conditions, or about its effects."""

    name: str
    maker: object
    ids: type[IntEnum]
    fields: dict[int, list[str]]
    defaults: dict[int, dict[str, object]]
    lists_of_values: dict[int, dict[str, str]]
    since: dict[str, float]


@dataclass(frozen=True)
class Written:
    """One condition or effect as it stands in a file."""

    fields: Fields
    types: dict[str, str]


def _kind(
    name: str, trigger: Trigger, dataset: ModuleType, ids: type[IntEnum], owner: type[Condition | Effect]
) -> Kind:
    """Collect it from the parts of the library, which has no types for them."""
    tables = vars(dataset)
    groups = cast("list[_Group]", vars(owner)["_link_list"])
    return Kind(
        name=name,
        maker=cast("object", getattr(trigger, f"new_{name}")),
        ids=ids,
        fields=cast("dict[int, list[str]]", tables["attributes"]),
        defaults=cast("dict[int, dict[str, object]]", tables["default_attributes"]),
        lists_of_values=cast("dict[int, dict[str, str]]", tables["attribute_presentation"]),
        since={link.name.lstrip("_"): link.support.since for group in groups for link in group.group if link.support},
    )


def kinds() -> tuple[Kind, Kind]:
    """Return the conditions and the effects."""
    scenario = blank()  # The library fills its lists when a scenario opens.
    trigger = new_trigger(scenario, "One")
    return (
        _kind("condition", trigger, conditions, conditions.ConditionId, Condition),
        _kind("effect", trigger, effects, effects.EffectId, Effect),
    )


def _json(value: object) -> Json:
    """Return a value that a JSON file can hold."""
    if isinstance(value, float) and math.isnan(value):
        return "NaN"
    if isinstance(value, bytes):
        return value.hex(" ")
    if isinstance(value, str):
        return value.rstrip("\0")
    if isinstance(value, list):
        return [_json(item) for item in cast("list[object]", value)]
    if value is None or isinstance(value, bool | float):
        return value
    return int(value) if isinstance(value, int) else type(value).__name__


def written_alone(kind: str, name: str) -> Written | None:
    """Save one condition or effect without any argument, and read it back.

    Each gets a file of its own, because one that is wrong makes the whole file unreadable.

    Returns:
        What stands in the file, or None when the library cannot read the file that it wrote.
    """
    scenario = blank()
    scenario.map_manager.map_size = SMALL_MAP
    trigger = new_trigger(scenario, "One")
    maker = cast("object", getattr(trigger, f"new_{kind}"))
    make = cast("Callable[[], object]", getattr(maker, name))
    _ = make()
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "one.aoe2scenario"
        saved(scenario, path)
        try:
            read = stored_in(path)
        except UnreadableError:
            return None
    struct = only_structure(only_structure(read.sections["Triggers"], "trigger_data"), f"{kind}_data")
    types = {field: str(part.datatype.var) for field, part in parts(struct).items()}
    return Written(fields_of(struct), types)


def _field(kind: Kind, number: int, name: str, written: Written) -> dict[str, Json]:
    stored_as = STORED_AS.get(name, name)
    defaults = {**kind.defaults.get(0, {}), **kind.defaults.get(number, {})}
    values = {**kind.lists_of_values.get(-1, {}), **kind.lists_of_values.get(number, {})}
    return {
        "name": name,
        "stored_as": stored_as,
        "file_type": written.types.get(stored_as),
        "list_of_values": values.get(name) or None,
        "default": _json(defaults.get(name)),
        "written_when_left_out": _json(written.fields.get(stored_as)),
        "since": kind.since.get(name),
    }


def _also_written(kind: Kind, names: list[str], written: Written) -> dict[str, Json]:
    """Return the fields that the library fills although this condition or effect does not use them."""
    used = {STORED_AS.get(name, name) for name in names} | {f"{kind.name}_type"} | FIXED
    found = {name: _json(value) for name, value in written.fields.items() if name not in used}
    return {name: value for name, value in found.items() if value not in (-1, "", [], None)}


def part_of_a_trigger(kind: Kind, member: IntEnum) -> Record:
    """Return the record of one condition or effect."""
    number, name = member.value, member.name.lower()
    function = cast("Callable[..., object] | None", getattr(kind.maker, name, None))
    names = [field for field in kind.fields.get(number, []) if field != f"{kind.name}_type"]
    written = written_alone(kind.name, name) if function else None
    problem = None if written else "unreadable without arguments" if function else "no function in the library"
    written = written or Written({}, {})
    return {
        "id": f"{kind.name}-{number}",
        "kind": kind.name,
        "name": name,
        "python": {
            "call": f"trigger.new_{kind.name}.{name}" if function else None,
            "arguments": list(inspect.signature(function).parameters) if function else [],
            "problem": problem,
            "fields": [_field(kind, number, field, written) for field in names],
            "also_written": _also_written(kind, names, written),
        },
    }


def parts_of_triggers() -> Iterator[Record]:
    """Give the record of every condition and effect. This takes about half a minute."""
    for kind in kinds():
        for member in kind.ids:
            yield part_of_a_trigger(kind, member)


def settings() -> Iterator[Record]:
    """Give the record of every other setting: its name, its type, and its value in an empty scenario."""
    scenario = blank()
    owners: dict[str, object] = {
        "map": scenario.map_manager,
        "tile": scenario.map_manager.terrain[0],
        "player": scenario.player_manager.players[1],
        "unit": scenario.unit_manager.add_unit(player=1, unit_const=4, x=1.5, y=1.5),
        "option": scenario.option_manager,
        "message": scenario.message_manager,
        "trigger": new_trigger(scenario, "One"),
    }
    for kind, owner in owners.items():
        for name in dir(owner):
            if name.startswith("_") or name in INTERNAL:
                continue
            value = cast("object", getattr(owner, name))
            if callable(value):
                continue
            python: dict[str, Json] = {"type": type(value).__name__, "default": None}
            if name in OF_THE_EXAMPLE.get(kind, ()):
                python["given"] = "when it is made"
            elif isinstance(value, int | float | str):
                python["default"] = _json(value)
            yield {
                "id": f"{kind}-{name.replace('_', '-')}",
                "kind": kind,
                "name": name,
                "python": python,
            }
