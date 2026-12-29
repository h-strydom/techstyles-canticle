"""Runs the arithmetic of the report script in Python, line for line from its text.

It knows only the few forms that these functions use. A line in another form fails the run, so the two cannot drift.
"""

import re
from collections.abc import Callable
from typing import cast

from crucible import report

_DECLARED = re.compile(r"^(?:int|float) (\w+) = (.+);$")


def _line(line: str) -> str:
    """Turn one line of XS that opens no block into Python."""
    if found := _DECLARED.match(line):
        return f"{found[1]} = {found[2]}"
    if not line.endswith(";"):
        raise AssertionError(f"Not understood: {line}")
    return line[:-1]


def _opening(line: str) -> str:
    """Turn a line that opens a block."""
    if found := re.match(r"^for \((\w+) = (.+); <= (.+)\) \{$", line):
        return f"for {found[1]} in range({found[2]}, {found[3]} + 1):"
    if found := re.match(r"^if \((.+)\) \{$", line):
        return f"if {found[1].replace('||', 'or')}:"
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
    """A match as far as the measure sees it: the counters of each player."""

    def __init__(self, teams: tuple[int, ...]) -> None:
        text = report.script(1, teams)
        self.counters: dict[int, dict[str, float]] = {n: {} for n in range(1, len(teams) + 1)}
        self._arrays: list[list[float]] = []
        self._out: set[int] = set()  # the players whose "defeated" variable is set
        self._gone: set[int] = set()  # the players who are no longer in the game
        self._space: dict[str, object] = {
            "cPlayers": len(teams),
            "xsPlayerAttribute": self._counter,
            "xsGetPlayerInGame": self._in_game,
            "true": True,
            "xsTriggerVariable": self._defeated,
            "xsArrayCreateFloat": self._create,
            "xsArrayGetFloat": self._get,
            "xsArraySetFloat": self._set,
        }
        self._space |= {name: name for name in cast("list[str]", re.findall(r"\bcAttribute\w+", text))}
        declared = cast("list[tuple[str, str]]", re.findall(r"(?m)^(?:int|float) (\w+) = ([-\d.]+);", text))
        self._space |= {name: float(value) if "." in value else int(value) for name, value in declared}
        names = {name for name, _ in declared}
        for name in ("crucibleTeam", "crucibleValueLost", "crucibleHold", "crucibleMeasure"):
            exec(_function(text, name, names), self._space)

    def _counter(self, player: int, name: str) -> float:
        return self.counters[player].get(name, 0.0)

    def _defeated(self, variable: int) -> int:
        return int(variable + 1 in self._out)

    def _in_game(self, player: int) -> bool:
        return player not in self._gone

    def _get(self, array: int, n: int) -> float:
        return self._arrays[array][n]

    def _create(self, size: int, value: float, _name: str) -> int:
        self._arrays.append([value] * size)
        return len(self._arrays) - 1

    def _set(self, array: int, n: int, value: float) -> None:
        self._arrays[array][n] = value

    def second(self) -> None:
        """Let a second of the game pass."""
        cast("Callable[[], None]", self._space["crucibleHold"])()
        cast("Callable[[], None]", self._space["crucibleMeasure"])()

    def broken(self, player: int) -> float:
        array = cast("int", self._space["crucibleBroken"])
        return self._arrays[array][player]

    def holds(self, player: int, units: float, *, lost: float = 0) -> None:
        """Set what a player has now, and what he has lost to others so far."""
        self.counters[player]["cAttributeValueCurrentUnits"] = units
        self.counters[player]["cAttributeValueKilledByOthers"] = lost

    def is_out(self, player: int) -> None:
        """Let the player be defeated, by the game or by a goal of the battle."""
        self._out.add(player)

    def leave(self, player: int) -> None:
        """Take the player out of the game."""
        self._gone.add(player)

    def left(self) -> float:
        """Give what the report would say that you still have."""
        return cast("float", self._space["crucibleLeft"])

    def you_destroyed(self, value: float) -> None:
        """Set the value of all that you have destroyed so far."""
        self.counters[1]["cAttributeTotalValueOfKills"] = value
