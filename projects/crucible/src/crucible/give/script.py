"""Writes the XS that gives players their pieces. A battle and the test bench put the same text in their scenario."""

from collections.abc import Mapping, Sequence

from crucible.give.commands import Change, Command, Gift

GIFTS_IN_A_ROW = 20
_PER_FUNCTION = 40  # A long function is a risk that no source speaks of.


def _line(command: Command, player: int, at: tuple[int, int], given: int) -> list[str]:
    if isinstance(command, Change):
        value = f"{command.value:.6f}"
        return [f"xsEffectAmount({command.effect}, {command.target}, {command.what}, {value}, {player});"]
    places = (divmod(given + i, GIFTS_IN_A_ROW) for i in range(command.count))
    return [
        f"xsCreateUnit({command.unit}, {player}, xsVectorSet({at[0] + 2 * x}.5, {at[1] + 2 * y}.5, 0.0));"
        for y, x in places
    ]


def script(gifts: Mapping[int, Sequence[Command]], starts: Mapping[int, tuple[int, int]], at_second: int = 0) -> str:
    """Return the XS that gives each player his commands, each once, when he has reached the age.

    `starts` is the tile where a player's gifts begin. Nothing is given before `at_second`.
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
                body += _line(each, player, starts[player], given)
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
