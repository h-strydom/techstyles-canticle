"""Runs the bookkeeping of the report script in Python, line for line from its text.

It knows only the few forms that these functions use. A line in another form fails the run, so the two cannot drift.
"""

import re
import struct
from collections.abc import Callable
from typing import cast

from crucible import report
from crucible.king import KingBonus

_DECLARED = re.compile(r"^(?:int|float|bool|vector) (\w+) = (.+);$")


def _line(line: str) -> str:
    """Turn one line of XS that opens no block into Python."""
    if found := _DECLARED.match(line):
        return f"{found[1]} = {_words(found[2])}"
    if not line.endswith(";"):
        raise AssertionError(f"Not understood: {line}")
    return _words(line[:-1])


def _words(line: str) -> str:
    """Turn the words of XS into those of Python. A whole number that is divided stays whole."""
    return line.replace("||", "or").replace("&&", "and").replace(" / 60", " // 60")


def _opening(line: str) -> str:
    """Turn a line that opens a block."""
    if found := re.match(r"^for \((\w+) = (.+); <= (.+)\) \{$", line):
        return f"for {found[1]} in range({found[2]}, {found[3]} + 1):"
    if found := re.match(r"^for \((\w+) = (.+); < (.+)\) \{$", line):
        return f"for {found[1]} in range({found[2]}, {found[3]}):"
    if found := re.match(r"^if \((.+)\) \{$", line):
        return f"if {_words(found[1])}:"
    raise AssertionError(f"Not understood: {line}")


def function_of(text: str, name: str, names: set[str]) -> str:
    """Give one function of a script as Python. `names` are those of the script that it changes."""
    found = re.search(rf"(?ms)^(?:void|int|float) {name}\((.*?)\) \{{\n(.*?)^\}}", text)
    assert found, name
    arguments = ", ".join(re.findall(r"(?:int|float|bool) (\w+)", found[1]))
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

    def __init__(
        self, teams: tuple[int, ...], kings: KingBonus | None = None, population: tuple[int, int] = (200, 200)
    ) -> None:
        text = report.script(1, teams, kings, population)
        self.variables: dict[int, int] = {}  # the trigger variables that the script set
        self._now: int = 0  # the game time
        self._units: float = 0.0
        self.written: list[bytes] = []
        self._arrays: list[list[int]] = []
        self._out: set[int] = set()  # the players whose "defeated" variable is set
        self._gone: set[int] = set()  # the players who are no longer in the game
        self.looks: int = 0  # how often the script asked for all units of a player
        self.fighters: dict[int, dict[int, int]] = {}  # of each player, what each of his units goes for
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
        declared = cast("list[tuple[str, str]]", re.findall(r"(?m)^(?:const )?(?:int|float) (\w+) = ([-\d.]+);", text))
        self._space |= {name: float(value) if "." in value else int(value) for name, value in declared}
        names = {name for name, _ in declared}
        switches = cast("list[tuple[str, str]]", re.findall(r"(?m)^const bool (\w+) = (true|false);", text))
        self._space |= {name: value == "true" for name, value in switches}
        found = cast("list[str]", re.findall(r"\bc(?:Attribute\w+|\w+Class)\b", text))
        self._space |= {name: name for name in found}
        self._space |= {"cAttributeValueCurrentUnits": "units", "cAttributeValueCurrentBuildings": "buildings"}
        self._space |= {
            "xsArrayCreateFloat": self._create,
            "xsArrayGetFloat": self._get,
            "xsArraySetFloat": self._set,
            "xsGetObjectCount": self._objects,
            "xsWriteInt": self._write_int,
            "xsWriteFloat": self._write_float,
            "xsEffectAmount": self._effect,
            "xsSetTriggerVariable": self.variables.__setitem__,
            "xsGetGameTime": lambda: self._now,
        }
        self._space |= {
            "cModResource": "cModResource",
            "xsGetPlayerUnitIds": self._unit_ids,
            "xsGetUnitTargetUnitId": self._target,
            "xsGetUnitOwner": self._owner,
            "xsArrayGetSize": self._size,
        }
        self.counts: dict[tuple[int, str | int], float] = {}  # what the game counts: by player and attribute or object
        for name in (
            *("crucibleTeam", "crucibleHold", "crucibleNote", "crucibleNow", "crucibleMost"),
            *("crucibleFirst", "crucibleCount", "crucibleTally", "crucibleMinute", "crucibleWriteTally"),
            *(
                "crucibleMake",
                "crucibleBase",
                "crucibleLimit",
                "crucibleKillsOf",
                "crucibleKingAims",
                "crucibleKingReward",
                "crucibleKingWatch",
            ),
            *("crucibleKingFell", "crucibleKings", "crucibleKingStart", "crucibleKingTrickle", "crucibleRazedOf"),
            *("crucibleStock", "crucibleGathered", "crucibleKeep", "crucibleShares", "crucibleCleared"),
            *("crucibleRelics", "crucibleRelicsFree", "crucibleRelicsCarried"),
        ):
            exec(function_of(text, name, names), self._space)

    def _counter(self, player: int, name: str) -> float:
        if name == "units":
            return self.counts.get((player, name), self._units)
        return self.counts.get((player, name), 0.0)

    def _write_int(self, value: int) -> None:
        self.written.append(struct.pack("<i", value))

    def _write_float(self, value: float) -> None:
        self.written.append(struct.pack("<f", value))

    def _effect(self, _how: str, what: int, way: str, amount: float, player: int) -> None:
        """Change a resource of a player, as the game would."""
        held = self.counts.get((player, what), 0.0) if way == "cAttributeAdd" else 0.0
        self.counts[player, what] = held + amount

    def _objects(self, player: int, name: str | int) -> int:
        return int(self.counts.get((player, name), 0))

    def _defeated(self, variable: int) -> int:
        return self.variables.get(variable, int(variable + 1 in self._out))

    def _in_game(self, player: int) -> bool:
        return player not in self._gone

    def _unit_ids(self, player: int, kind: int, array: int) -> int:
        """Give a player's units: his King as the number 1000 and his own, his fighters from 100 times his number."""
        self.looks += kind < 0
        found = (
            list(self.fighters.get(player, {}))
            if kind < 0
            else [1000 + player]
            if self.counts.get((player, kind), 0)
            else []
        )
        if array < 0:
            return self._create_of(found)
        self._arrays[array][:] = found
        return array

    def _target(self, unit: int) -> int:
        return self.fighters[unit // 100].get(unit, -1)

    def _owner(self, unit: int) -> int:
        return unit - 1000 if unit >= 1000 else 0

    def _size(self, array: int) -> int:
        return len(self._arrays[array])

    def _create_of(self, found: list[int]) -> int:
        self._arrays.append(list(found))
        return len(self._arrays) - 1

    def aim(self, by: int, of: int | None, men: int = 1) -> None:
        """Let so many of a player's units go for the King of another, or let all of his go for nothing."""
        self.fighters[by] = {} if of is None else {100 * by + n: 1000 + of for n in range(men)}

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
        cast("Callable[[], None]", self._space["crucibleShares"])()
        cast("Callable[[], None]", self._space["crucibleRelics"])()
        cast("Callable[[], None]", self._space["crucibleNote"])()
        cast("Callable[[], None]", self._space["crucibleTally"])()
        cast("Callable[[], None]", self._space["crucibleMinute"])()

    def relics_free(self) -> int:
        """Ask the script how many Relics lie on the map."""
        return cast("Callable[[], int]", self._space["crucibleRelicsFree"])()

    def tick(self, now: int | None = None) -> None:
        """Let the game take one step, at this second, as far as the rule for the Kings goes."""
        self._now = self._now if now is None else now
        cast("Callable[[], None]", self._space["crucibleKings"])()
        cast("Callable[[], None]", self._space["crucibleKingTrickle"])()

    def tail(self) -> bytes:
        """Give what the script writes behind the start of its file."""
        self.written.clear()
        cast("Callable[[], None]", self._space["crucibleWriteTally"])()
        return b"".join(self.written)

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
