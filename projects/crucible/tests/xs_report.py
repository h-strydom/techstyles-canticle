"""Runs the bookkeeping of the report script in Python, line for line from its text.

It knows only the few forms that these functions use. A line in another form fails the run, so the two cannot drift.
"""

import re
from collections.abc import Callable
from typing import cast

from crucible import report

_DECLARED = re.compile(r"^(?:int|float|bool) (\w+) = (.+);$")


def _line(line: str) -> str:
    """Turn one line of XS that opens no block into Python."""
    if found := _DECLARED.match(line):
        return f"{found[1]} = {found[2].replace('||', 'or').replace('&&', 'and')}"
    if not line.endswith(";"):
        raise AssertionError(f"Not understood: {line}")
    return line[:-1]


def _opening(line: str) -> str:
    """Turn a line that opens a block."""
    if found := re.match(r"^for \((\w+) = (.+); <= (.+)\) \{$", line):
        return f"for {found[1]} in range({found[2]}, {found[3]} + 1):"
    if found := re.match(r"^if \((.+)\) \{$", line):
        return f"if {found[1].replace('||', 'or').replace('&&', 'and')}:"
    raise AssertionError(f"Not understood: {line}")


def _function(text: str, name: str, names: set[str]) -> str:
    found = re.search(rf"(?ms)^(?:void|int|float) {name}\((.*?)\) \{{\n(.*?)^\}}", text)
    assert found, name
    arguments = ", ".join(re.findall(r"(?:int|float) (\w+)", found[1]))
    body = found[2]
    lines = [f"def {name}({arguments}):"]
    changed = sorted(n for n in names if re.search(rf"(?m)^\s*{n} = ", body))
    if changed:
        lines.append(f"    global {', '.join(changed)}")
    depth = 1
    for raw in body.splitlines():
        line = raw.split("//")[0].strip()
        if not line:
            continue
        if line == "}":
            depth -= 1
            continue
        opens = line.endswith("{")
        lines.append("    " * depth + (_opening(line) if opens else _line(line)))
        depth += opens
    return "\n".join(lines)


class Match:
    """A match as far as the report sees it: who is defeated, who is in the game, and what you have."""

    def __init__(self, teams: tuple[int, ...]) -> None:
        text = report.script(1, teams)
        self._units: float = 0.0
        self._arrays: list[list[int]] = []
        self._out: set[int] = set()  # the players whose "defeated" variable is set
        self._gone: set[int] = set()  # the players who are no longer in the game
        self._space: dict[str, object] = {
            "cPlayers": len(teams),
            "cAttributeValueCurrentUnits": "units",
            "cAttributeValueCurrentBuildings": "buildings",
            "xsPlayerAttribute": self._counter,
            "xsGetPlayerInGame": self._in_game,
            "true": True,
            "false": False,
            "xsTriggerVariable": self._defeated,
            "xsArrayCreateInt": self._create,
            "xsArrayGetInt": self._get,
            "xsArraySetInt": self._set,
        }
        declared = cast("list[tuple[str, str]]", re.findall(r"(?m)^(?:int|float) (\w+) = ([-\d.]+);", text))
        self._space |= {name: float(value) if "." in value else int(value) for name, value in declared}
        names = {name for name, _ in declared}
        for name in ("crucibleTeam", "crucibleHold", "crucibleNote"):
            exec(_function(text, name, names), self._space)

    def _counter(self, _player: int, name: str) -> float:
        return self._units if name == "units" else 0.0

    def _defeated(self, variable: int) -> int:
        return int(variable + 1 in self._out)

    def _in_game(self, player: int) -> bool:
        return player not in self._gone

    def _get(self, array: int, n: int) -> int:
        return self._arrays[array][n]

    def _create(self, size: int, value: int, _name: str) -> int:
        self._arrays.append([value] * size)
        return len(self._arrays) - 1

    def _set(self, array: int, n: int, value: int) -> None:
        self._arrays[array][n] = value

    def second(self, now: int) -> None:
        """Let the game reach a second."""
        self._space["crucibleSecond"] = now
        cast("Callable[[], None]", self._space["crucibleHold"])()
        cast("Callable[[], None]", self._space["crucibleNote"])()

    def fell(self, player: int) -> int:
        """Give the second that the report holds for a player's fall."""
        return self._arrays[cast("int", self._space["crucibleFell"])][player]

    def holds(self, units: float) -> None:
        """Set what you have now."""
        self._units = units

    def is_out(self, player: int) -> None:
        """Let the player be defeated, by the game or by a goal of the battle."""
        self._out.add(player)

    def leave(self, player: int) -> None:
        """Take the player out of the game."""
        self._gone.add(player)

    def left(self) -> float:
        """Give what the report would say that you still have."""
        return cast("float", self._space["crucibleLeft"])
