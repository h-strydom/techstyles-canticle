"""Writes the XS that gives players their pieces. A battle and the test bench put the same text in their scenario."""

from collections.abc import Mapping, Sequence
from typing import cast

from crucible.give.commands import RAISE
from crucible.give.model import Change, Command, Gift

GIFTS_IN_A_ROW = 20
_PER_FUNCTION = 40  # A long function is a risk that no source speaks of.


# Where a player's gifts stand: the tile where rows of them begin, or the tiles themselves, used in turn.
type Start = tuple[int, int] | Sequence[tuple[int, int]]


def _tile(at: Start, number: int) -> tuple[int, int]:
    if isinstance(at, tuple):
        y, x = divmod(number, GIFTS_IN_A_ROW)
        return cast("int", at[0]) + 2 * x, cast("int", at[1]) + 2 * y
    return at[number % len(at)]


def line(command: Command, player: int | str, at: Start, given: int) -> list[str]:
    if isinstance(command, Change):
        value = f"{command.value:.6f}"
        if command.effect == RAISE:
            below = f"xsPlayerAttribute({player}, {command.target}) < {value}"
            raised = f"xsEffectAmount(cModResource, {command.target}, {command.what}, {value}, {player});"
            return [f"if ({below}) {{ {raised} }}"]
        return [f"xsEffectAmount({command.effect}, {command.target}, {command.what}, {value}, {player});"]
    return [
        f"xsCreateUnit({command.unit}, {player}, xsVectorSet({x}.5, {y}.5, 0.0));"
        for x, y in (_tile(at, given + i) for i in range(command.count))
    ]


def script(gifts: Mapping[int, Sequence[Command]], starts: Mapping[int, Start], at_second: int = 0) -> str:
    """Return the XS that gives each player his commands, each once, when he has reached the age.

    `starts` says where each player's gifts stand. Nothing is given before `at_second`.
    """
    flags: list[str] = []
    functions: list[str] = []
    steps: list[str] = []
    for player, all_of_his in sorted(gifts.items()):
        given = 0
        for age in sorted({each.age for each in all_of_his}):
            flag = f"crucibleGiven{player}Age{age}"
            flags.append(f"bool {flag} = false;")
            body: list[str] = []
            for each in (c for c in all_of_his if c.age == age):
                body += line(each, player, starts[player], given)
                given += each.count if isinstance(each, Gift) else 0
            condition = f"({flag} == false) && (xsPlayerAttribute({player}, cAttributeCurrentAge) >= {age}.0)"
            steps += [f"    if ({condition}) {{", f"        {flag} = true;"]
            for first in range(0, len(body), _PER_FUNCTION):
                name = f"crucibleGive{player}Age{age}Part{first // _PER_FUNCTION}"
                chunk = body[first : first + _PER_FUNCTION]
                functions += [f"void {name}() {{", *(f"    {each}" for each in chunk), "}"]
                steps.append(f"        {name}();")
            steps.append("    }")
    rule = ["rule crucibleGive", "    active", "    highFrequency", "{"]
    rule += [f"    if (xsGetGameTime() < {at_second}) {{", "        return;", "    }", *steps, "}"]
    return "\n".join([*flags, "", *functions, *rule, ""])
