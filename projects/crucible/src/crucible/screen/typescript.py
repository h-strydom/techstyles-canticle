"""Writes the types of the screen, and the checks of what arrives there, from `values.py`.

`uv run python -m crucible.screen.typescript` writes the file anew. A test fails while it differs.
"""

import sys
from collections.abc import Iterator
from dataclasses import is_dataclass
from pathlib import Path
from types import NoneType, UnionType
from typing import Literal, cast, get_args, get_origin, get_type_hints

from crucible.screen import run_values, values

TARGET = Path(__file__).parents[3] / "screens" / "src" / "values.ts"
ROOTS = (
    *(values.Screen, values.Match, values.Home, values.Export, values.Choice, values.Shop),
    values.Glory,
    values.CrownShop,
    values.History,
    values.FeatsPage,
    values.ItemsPage,
    *(values.YourCivs, values.Options),
    run_values.RunPage,
)
NAMED: dict[str, object] = {
    "RewardKind": values.RewardKind,
    "MatchState": values.MatchState,
    "Kind": values.Kind,
    "Level": values.Level,
    "MapRow": values.MapRow,
    "Arrow": values.Arrow,
}
# What the screens import. All else in the file is only used in it, and nothing unused may stay.
CHECKS = (
    *("Screen", "Match", "Home", "Export", "Choice", "Shop", "YourCivs", "Options", "Glory", "History", "ItemsPage"),
    "CrownShop",
    *("RunPage", "FeatsPage"),
)
TYPES = (
    *("Screen", "Match", "Board", "Seat", "Modifier", "Home", "SaveLine", "Export", "Choice", "CivCard", "Shop"),
    *("Offer", "YourCivs", "Place", "Option", "YourCiv", "Level"),
    *("Glory", "Upgrade", "CrownShop", "CrownUpgrade", "Entry"),
    *("History", "Past", "Figure", "Group", "ItemsPage", "ItemCard"),
    *("RunPage", "RunBattle", "RunBoon", "RunTheme"),
    *("FeatCard", "GoalCard", "FeatsPage"),
)
SENT = "Pretended"  # what only goes to the core needs no check
PLAIN = {str: "text", int: "count", float: "count", bool: "flag"}
HEAD = """// Made by `uv run python -m crucible.screen.typescript` from screen/values.py. Do not edit.
"""


def _parts(kind: object) -> tuple[object, ...]:
    return cast("tuple[object, ...]", get_args(kind))


def _hints(kind: type) -> dict[str, object]:
    return cast("dict[str, object]", get_type_hints(kind))


def _words(kind: object) -> str:
    return ", ".join(f'"{each}"' for each in _parts(kind))


def _check(kind: object, used: set[str]) -> str:
    """Give the check of one type, and note which helpers it needs."""
    origin, parts = cast("object", get_origin(kind)), _parts(kind)
    for name, named in NAMED.items():
        if kind == named:
            return f"is{name}"
    if isinstance(kind, type) and is_dataclass(kind):
        return f"is{kind.__name__}"
    if kind in PLAIN:
        used.add(PLAIN[kind])
        return PLAIN[kind]
    if origin is tuple:
        used.add("list")
        return f"list({_check(parts[0], used)})"
    if origin is UnionType and NoneType in parts:
        used.add("optional")
        return f"optional({_check(next(each for each in parts if each is not NoneType), used)})"
    raise TypeError(f"The screen has no check for {kind}.")


def _records(kind: type, done: set[type]) -> Iterator[type]:
    """Give a record and those it holds, each before the first that uses it."""
    for each in _hints(kind).values():
        for part in (each, *_parts(each)):
            if isinstance(part, type) and is_dataclass(part):
                yield from _records(part, done)
    if kind not in done:
        done.add(kind)
        yield kind


def _record(kind: type, used: set[str]) -> str:
    hints = _hints(kind)
    lines = "".join(f"  {name}: {_check(hint, used)},\n" for name, hint in hints.items())
    return _const(kind.__name__, f"record({{\n{lines}}})")


def _const(name: str, check: str) -> str:
    """Give the check of a name, and its type when the screens use it."""
    public = "export " if name in CHECKS else ""
    block = f"{public}const is{name} = {check};\n"
    return block + (f"export type {name} = Checked<typeof is{name}>;\n" if name in TYPES else "")


def render() -> str:
    """Give the whole file."""
    used = {"oneOf", "record"}
    sent = " | ".join(f'"{each}"' for each in _parts(values.Pretended))
    blocks = [f"export type {SENT} = {sent};\n"]
    for name, kind in NAMED.items():
        assert get_origin(kind) is Literal, name
        blocks.append(_const(name, f"oneOf({_words(kind)})"))
    done: set[type] = set()
    blocks += [_record(each, used) for root in ROOTS for each in _records(root, done)]
    helpers = ", ".join(sorted(used, key=str.lower))
    imports = f'import {{ type Checked, {helpers} }} from "./shape.ts";\n'
    return "\n".join([HEAD + imports, *blocks])


def main() -> int:
    """Write the file."""
    _ = TARGET.write_text(render(), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
