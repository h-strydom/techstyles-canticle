"""Runs the script of the sites as Python, against a game that holds hit points and variables as the game does.

The script uses only what this reads: functions, one rule, `if`, `while`, assignments and calls.
"""

import math
import re
from collections.abc import Callable

from crucible.sites.script import FIRST_VARIABLE

START = 45.0  # hit points of every unit before anything


def half_up(value: float) -> float:
    return math.floor(value + 0.5)


def _constants(script: str) -> dict[str, str]:
    """Return each constant of the game that the script names, as its own name."""
    found: list[str] = re.findall(r"\bc[A-Z]\w*", script)
    return {name: name for name in found}


def _python(script: str) -> str:
    code = re.sub(r"//.*", "", script)
    code = re.sub(r"rule (\w+)[^{]*\{", r"void \1() {", code)
    names: list[str] = re.findall(r"^int (\w+) = -1;", code, re.M)
    out: list[str] = []
    depth = 0
    for raw in code.splitlines():
        line = raw.strip().rstrip(";")
        if not line:
            continue
        if line == "}":
            depth -= 1
            continue
        line = line.replace("&&", "and").replace("||", "or").replace("true", "True").replace("false", "False")
        opens = line.endswith("{")
        line = line.removesuffix("{").strip()
        if head := re.match(r"(?:void|int|float) (\w+)\((.*)\)$", line):
            args = re.sub(r"\b(int|float) ", "", head[2])
            out.append("    " * depth + f"def {head[1]}({args}):")
            out.extend("    " * (depth + 1) + f"global {name}" for name in names)
        elif block := re.match(r"(if|while) \((.*)\)$", line):
            out.append("    " * depth + f"{block[1]} {block[2]}:")
        else:
            out.append("    " * depth + re.sub(r"^(int|float|bool) ", "", line))
        depth += opens
    return "\n".join(out)


class Game:
    """One match: the variables of the scenario are kept in a saved game, what the script holds itself may not be."""

    def __init__(self, script: str, rounding: Callable[[float], float] = half_up) -> None:
        self.script: str = script
        self.rounding: Callable[[float], float] = rounding
        self.variables: dict[int, int] = {}
        self.points: dict[tuple[int, int], float] = {}
        self.resources: dict[tuple[int, str], float] = {}
        self.added: dict[tuple[int, int | str, str], float] = {}
        self.gone: set[int] = set()
        self._names: dict[str, object] = {}
        self.load()

    def load(self) -> None:
        """Start the script again, as after a saved game that kept only what the scenario holds."""
        self._names = {
            "xsTriggerVariable": self._variable,
            "xsSetTriggerVariable": self._set_variable,
            "xsGetPlayerInGame": self._in_game,
            "xsGetObjectAttribute": self._attribute,
            "xsEffectAmount": self._effect,
        }
        self._names.update(_constants(self.script))
        exec(_python(self.script), self._names)

    def _variable(self, number: int) -> int:
        return self.variables.get(number, 0)

    def _set_variable(self, number: int, value: int) -> None:
        self.variables[number] = value

    def _in_game(self, player: int) -> bool:
        return player not in self.gone

    def _attribute(self, player: int, unit: int, *_: object) -> float:
        return self.hit_points(player, unit)

    def hit_points(self, player: int, unit: int) -> float:
        return self.points.get((player, unit), START)

    def _effect(self, effect: str, target: int | str, what: str, value: float, player: int) -> None:
        if what in ("cHitpoints", "cFoodCost"):
            assert isinstance(target, int)
            before = self.hit_points(player, target)
            after = before * value if effect == "cMulAttribute" else before + value
            self.points[player, target] = self.rounding(after)
            return
        if effect == "cModResource":
            assert isinstance(target, str)
            self.resources[player, target] = self.resources.get((player, target), 0) + value
        else:
            self.added[player, target, what] = self.added.get((player, target, what), 0) + value

    def second(self) -> None:
        rule = self._names["crucibleSites"]
        assert callable(rule)
        _ = rule()

    def hand(self, site: int, player: int) -> None:
        """Let the triggers give a site to a player, and the script see it."""
        self.variables[FIRST_VARIABLE + site] = player
        self.second()
