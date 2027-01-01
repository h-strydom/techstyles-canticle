"""Writes the XS that gives players their pieces. A battle and the test bench put the same text in their scenario."""

from collections.abc import Iterable, Mapping, Sequence
from typing import cast

from crucible.give.commands import RAISE
from crucible.give.model import Change, Command, Gift, Lasting

GIFTS_IN_A_ROW = 20
_PER_FUNCTION = 40  # A long function is a risk that no source speaks of.


# Where a player's gifts stand: the tile where rows of them begin, or the tiles themselves, used in turn.
type Start = tuple[int, int] | Sequence[tuple[int, int]]


def _tile(at: Start, number: int) -> tuple[int, int]:
    if isinstance(at, tuple):
        y, x = divmod(number, GIFTS_IN_A_ROW)
        return cast("int", at[0]) + 2 * x, cast("int", at[1]) + 2 * y
    return at[number % len(at)]


# A unit without a cost reads -1. A cost below that is a discount that came after the price was moved.
COST = [
    "float crucibleCost(int p = 1, int unit = 0, int what = 0) {",
    "    float v = 0.0;",
    "    v = v + xsGetObjectAttribute(p, unit, what);",
    "    if ((v > -1.001) && (v < -0.999)) {",
    "        return (0.0);",
    "    }",
    "    return (v);",
    "}",
]
GOLD = [
    "void crucibleGold(int p = 1, int unit = 0) {",
    "    float food = crucibleCost(p, unit, cFoodCost);",
    "    float wood = crucibleCost(p, unit, cWoodCost);",
    "    float stone = crucibleCost(p, unit, cStoneCost);",
    "    float rest = food + wood + stone;",
    "    if (rest != 0.0) {",
    "        float gold = crucibleCost(p, unit, cGoldCost) + rest;",
    "        xsEffectAmount(cSetAttribute, unit, cFoodCost, 0.0, p);",
    "        xsEffectAmount(cSetAttribute, unit, cWoodCost, 0.0, p);",
    "        xsEffectAmount(cSetAttribute, unit, cStoneCost, 0.0, p);",
    "        xsEffectAmount(cSetAttribute, unit, cGoldCost, gold, p);",
    "    }",
    "}",
]


# The gold of a unit goes into the one that it costs most of beside it, and into food where it costs nothing else.
NO_GOLD = [
    "void crucibleNoGold(int p = 1, int unit = 0) {",
    "    float gold = crucibleCost(p, unit, cGoldCost);",
    "    if (gold != 0.0) {",
    "        float most = crucibleCost(p, unit, cFoodCost);",
    "        int into = cFoodCost;",
    "        if (crucibleCost(p, unit, cWoodCost) > most) {",
    "            most = crucibleCost(p, unit, cWoodCost);",
    "            into = cWoodCost;",
    "        }",
    "        if (crucibleCost(p, unit, cStoneCost) > most) {",
    "            into = cStoneCost;",
    "        }",
    "        float sum = crucibleCost(p, unit, into) + gold;",
    "        xsEffectAmount(cSetAttribute, unit, cGoldCost, 0.0, p);",
    "        xsEffectAmount(cSetAttribute, unit, into, sum, p);",
    "    }",
    "}",
]


def moves(how: Iterable[str]) -> list[str]:
    """Give the functions that these ways of lasting commands call."""
    used = set(how)
    if not used & {"gold", "no_gold"}:
        return []
    return [*COST, *(GOLD if "gold" in used else []), *(NO_GOLD if "no_gold" in used else [])]


def _change(command: Change, player: int | str) -> str:
    if command.effect == "xsResearchTechnology":
        return f"{command.effect}({command.target}, true, false, {player});"
    value = f"{command.value:.6f}"
    if command.effect == RAISE:
        below = f"xsPlayerAttribute({player}, {command.target}) < {value}"
        raised = f"xsEffectAmount(cModResource, {command.target}, {command.what}, {value}, {player});"
        return f"if ({below}) {{ {raised} }}"
    where = "" if command.place is None else f", {command.place}"
    return f"xsEffectAmount({command.effect}, {command.target}, {command.what}, {value}, {player}{where});"


def line(command: Command, player: int | str, at: Start, given: int) -> list[str]:
    if isinstance(command, Lasting):
        if command.how == "off":
            return [f"xsEffectAmount(cEnableObject, {command.unit}, cAttributeDisable, 0.000000, {player});"]
        if command.how == "nothing":
            return [f"xsEffectAmount(cModResource, {command.unit}, cAttributeSet, 0.000000, {player});"]
        move = "crucibleGold" if command.how == "gold" else "crucibleNoGold"
        return [f"{move}({player}, {command.unit});"]
    if isinstance(command, Change):
        return [_change(command, player)]
    return [
        f"xsCreateUnit({command.unit}, {player}, xsVectorSet({x}.5, {y}.5, 0.0));"
        for x, y in (_tile(at, given + i) for i in range(command.count))
    ]


def _of(command: Command) -> int:
    return command.of if isinstance(command, Change) else 0


def script(gifts: Mapping[int, Sequence[Command]], starts: Mapping[int, Start], at_second: int = 0) -> str:
    """Return the XS that gives each player his commands, each once, when he has reached the age.

    `starts` says where each player's gifts stand. Nothing is given before `at_second`.
    """
    flags: list[str] = []
    functions: list[str] = []
    steps: list[str] = []
    kept: list[str] = []
    for player, all_of_his in sorted(gifts.items()):
        given = 0
        for age, of in sorted({(each.age, _of(each)) for each in all_of_his}):
            part = f"{player}Age{age}" + (f"Of{of}" if of else "")
            flag = f"crucibleGiven{part}"
            flags.append(f"bool {flag} = false;")
            body: list[str] = []
            lasting = [c for c in all_of_his if (c.age, _of(c)) == (age, of) and isinstance(c, Lasting)]
            if lasting:
                name = f"crucibleKeep{part}"
                parts = range(0, len(lasting), _PER_FUNCTION)
                for piece, first in enumerate(parts):
                    lines = [t for c in lasting[first : first + _PER_FUNCTION] for t in line(c, player, (0, 0), 0)]
                    functions += [f"void {name}Part{piece}() {{", *(f"    {one}" for one in lines), "}"]
                kept += [f"        if ({flag}) {{", *(f"            {name}Part{n}();" for n in range(len(parts)))]
                kept.append("        }")
            for each in (c for c in all_of_his if (c.age, _of(c)) == (age, of) and not isinstance(c, Lasting)):
                body += line(each, player, starts[player], given)
                given += each.count if isinstance(each, Gift) else 0
            condition = f"({flag} == false) && (xsPlayerAttribute({of or player}, cAttributeCurrentAge) >= {age}.0)"
            steps += [f"    if ({condition}) {{", f"        {flag} = true;"]
            for first in range(0, len(body), _PER_FUNCTION):
                name = f"crucibleGive{part}Part{first // _PER_FUNCTION}"
                chunk = body[first : first + _PER_FUNCTION]
                functions += [f"void {name}() {{", *(f"    {each}" for each in chunk), "}"]
                steps.append(f"        {name}();")
            steps.append("    }")
    rule = ["rule crucibleGive", "    active", "    highFrequency", "{"]
    rule += [f"    if (xsGetGameTime() < {at_second}) {{", "        return;", "    }", *steps]
    if kept:
        flags.append("int crucibleKeptAt = -1;")
        rule += ["    if (xsGetGameTime() != crucibleKeptAt) {", "        crucibleKeptAt = xsGetGameTime();"]
        rule += [*kept, "    }"]
    how = (c.how for each in gifts.values() for c in each if isinstance(c, Lasting))
    return "\n".join([*flags, "", *moves(how), *functions, *rule, "}", ""])
