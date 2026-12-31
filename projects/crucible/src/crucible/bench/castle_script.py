"""Writes the XS of a castle match: it orders the training and the research, and writes down what came of it.

The file is that of the other matches (`reading.py`). A line is one field of one unit of one player. Nothing here was
yet seen in the game. Functions: https://ugc.aoe2.rocks/general/xs/functions/functions/
"""

from crucible.bench.castle import CastlePlan, Holder, Unit
from crucible.bench.reading import GIVE_AT, MAGIC, VERSION

# What is read of each unit of each player, in this order.
# By its number of the game, and the damage class where one is needed.
_ATTRIBUTES = {
    "hp": "0, -1",
    "melee": "9, 4",
    "pierce": "9, 3",
    "range": "12, -1",
    "reload": "10, -1",
    "armor": "8, 4",
    "pierce_armor": "8, 3",
}
# What shows the form of a unit. It is read on the unit that stands, and as what the player's own Elite unit has.
SHOWN = tuple(_ATTRIBUTES)
FORM = "form_"
FIELDS = (
    *("age", "available", "trained", "ordered", "state", "count", "object"),
    *SHOWN,
    *(FORM + each for each in SHOWN),
)
CASTLE_STAGE, TRAINED_STAGE, IMPERIAL_STAGE, RESEARCHED_STAGE, AGAIN_STAGE = 1, 2, 3, 4, 5
_STOCK = 20000
# The second, and what happens then. A Castle unit takes less than 60 seconds, a research less than 100.
_AGES = {8: (101,), 11: (102,), 78: (103,)}
_TRAIN, _RESEARCH, _AGAIN = 16, 88, 192
_STAGES = {17: CASTLE_STAGE, 75: TRAINED_STAGE, 86: IMPERIAL_STAGE, 190: RESEARCHED_STAGE, 260: AGAIN_STAGE}

type Slot = tuple[Holder, Unit, int]  # The last is which building of its kind the player uses for the unit.


def slots(found: CastlePlan) -> list[Slot]:
    """Give each unit of each player, in the order of the lines."""
    return [
        (holder, found.unit(key), [found.unit(k).at for k in holder.units[:place]].count(found.unit(key).at))
        for holder in found.holders
        for place, key in enumerate(holder.units)
    ]


def _helpers() -> list[str]:
    return [
        "int crucibleBuilding(int p = 1, int kind = 82, int which = 0) {",
        "    int found = xsGetPlayerUnitIds(p, kind, -1);",
        "    if (which < xsArrayGetSize(found)) {",
        "        return (xsArrayGetInt(found, which));",
        "    }",
        "    return (-1);",
        "}",
        "// The first unit of this player with one of two numbers that is not `old`.",
        "int crucibleFind(int p = 1, int form = 0, int base = 0, int old = -1) {",
        "    int kind = form;",
        "    for (turn = 0; < 2) {",
        "        int found = xsGetPlayerUnitIds(p, kind, -1);",
        "        for (at = 0; < xsArrayGetSize(found)) {",
        "            int each = xsArrayGetInt(found, at);",
        "            if (each != old) {",
        "                return (each);",
        "            }",
        "        }",
        "        kind = base;",
        "    }",
        "    return (-1);",
        "}",
    ]


def _value(field: str) -> list[str]:
    """Give the statements that leave one field of the unit in `v`."""
    if field in _ATTRIBUTES or field == "object":
        call = "xsGetUnitObjectId(who)" if field == "object" else f"xsGetUnitAttribute(who, {_ATTRIBUTES[field]})"
        return ["v = -1.0;", f"if (who >= 0) {{ v = 0.0; v = v + {call}; }}"]
    if field == "available":
        return ["v = 0.0;", "if (xsIsObjectAvailable(kind, p)) { v = 1.0; }"]
    if field == "count":
        return ["v = 0.0;", "v = v + xsGetObjectCount(p, kind);", "v = v + xsGetObjectCount(p, elite);"]
    said = {
        "age": "xsPlayerAttribute(p, cAttributeCurrentAge)",
        "trained": "trained",
        "ordered": "ordered",
        "state": "xsGetTechState(tech, p)",
    }
    if field.startswith(FORM):
        said[field] = f"xsGetObjectAttribute(p, elite, {_ATTRIBUTES[field.removeprefix(FORM)]})"
    return ["v = 0.0;", f"v = v + {said[field]};"]


def _reader() -> list[str]:
    """Give the one function that writes all fields of one unit of one player."""
    text = [
        "void crucibleSlot(int line = 0, int stage = 0, int p = 1, int kind = 0, int elite = 0, int tech = 0,",
        "    int who = -1, int trained = 0, int ordered = 0) {",
        "    float v = 0.0;",
    ]
    for place, field in enumerate(FIELDS):
        text += [f"    {each}" for each in _value(field)]
        text += [f"    xsWriteInt(line + {place});", "    xsWriteInt(stage);", "    xsWriteFloat(v);"]
    return [*text, "}"]


def _stage(found: list[Slot], stage: int) -> list[str]:
    """Give the function that writes one stage."""
    text = [f"void crucibleStage{stage}() {{", "    xsCreateFile(true);"]
    text += [
        f"    crucibleSlot({n * len(FIELDS)}, {stage}, {holder.player}, {unit.base}, {unit.form}, {unit.research}, "
        + f"crucibleUnit{n}, crucibleTrained{n}, crucibleOrdered{n});"
        for n, (holder, unit, _) in enumerate(found)
    ]
    return [
        *text,
        "    xsWriteInt(-1);",
        f"    xsWriteInt({stage});",
        "    xsWriteFloat(0.0);",
        "    xsCloseFile();",
        "}",
    ]


def _order(found: list[Slot], name: str, call: str) -> list[str]:
    """Order at each unit's building, and keep whether the game took the order."""
    text = [f"void {name}() {{", "    int building = -1;"]
    for n, (holder, unit, which) in enumerate(found):
        text += [f"    building = crucibleBuilding({holder.player}, {unit.at}, {which});"]
        text += [f"    if ({call.format(base=unit.base, research=unit.research)}) {{ {name}Kept{n}(); }}"]
    text.append("}")
    return text


def _find(found: list[Slot], name: str, *, newer: bool) -> list[str]:
    """Remember the unit that is read. `newer` takes another one than before, if there is one."""
    text = [f"void {name}() {{", "    int each = -1;"]
    for n, (holder, unit, _) in enumerate(found):
        old = f"crucibleUnit{n}" if newer else "-1"
        text += [f"    each = crucibleFind({holder.player}, {unit.form}, {unit.base}, {old});"]
        text += [f"    crucibleUnit{n} = each;"]
    text.append("}")
    return text


def _kept(found: list[Slot], name: str, variable: str) -> list[str]:
    return [line for n in range(len(found)) for line in (f"void {name}Kept{n}() {{", f"    {variable}{n} = 1;", "}")]


def script(found: CastlePlan) -> str:
    """Return the script of a castle match."""
    units = slots(found)
    players = [holder.player for holder in found.holders]
    text = [
        f"int crucibleTrained{n} = 0;\nint crucibleOrdered{n} = 0;\nint crucibleUnit{n} = -1;"
        for n in range(len(units))
    ]
    text += ["int crucibleStep = 0;", *_helpers()]
    text += _kept(units, "crucibleTrain", "crucibleTrained") + _kept(units, "crucibleResearch", "crucibleOrdered")
    text += _order(units, "crucibleTrain", "xsTrainObject(building, {base}, 1)")
    text += _order(units, "crucibleResearch", "xsInitiateResearch(building, {research})")
    text += _find(units, "crucibleFirst", newer=False) + _find(units, "crucibleNewest", newer=True)
    text += _reader()
    for stage in _STAGES.values():
        text += _stage(units, stage)
    stock = [
        f"xsEffectAmount(cModResource, cAttribute{each}, cAttributeSet, {_STOCK}, {p});"
        for p in players
        for each in ("Food", "Wood", "Stone", "Gold")
    ]
    steps: dict[int, list[str]] = {
        second: [f"xsResearchTechnology({t}, true, false, {p});" for t in ts for p in players]
        for second, ts in _AGES.items()
    }
    steps[GIVE_AT + 1] = stock
    steps[_TRAIN] = ["crucibleTrain();"]
    steps[_RESEARCH] = ["crucibleResearch();"]
    steps[_AGAIN] = ["crucibleTrain();"]
    for second, stage in _STAGES.items():
        found_first = {TRAINED_STAGE: ["crucibleFirst();"], AGAIN_STAGE: ["crucibleNewest();"]}.get(stage, [])
        steps[second] = [*found_first, f"crucibleStage{stage}();"]
    text += ["rule crucibleBench", "    active", "    highFrequency", "{", "    int now = xsGetGameTime();"]
    text += ["    if (crucibleStep == 0) {", "        xsCreateFile(false);", f"        xsWriteInt({MAGIC});"]
    text += [f"        xsWriteInt({VERSION});", f"        xsWriteInt({found.mark});", "        xsCloseFile();"]
    text += ["        crucibleStep = 1;", "    }"]
    for place, (second, body) in enumerate(sorted(steps.items()), start=1):
        text += [f"    if ((crucibleStep == {place}) && (now >= {second})) {{"]
        text += [f"        {each}" for each in body]
        if second == max(steps):
            text.append('        xsChatData("Crucible bench: done. You can leave the match.");')
        text += [f"        crucibleStep = {place + 1};", "    }"]
    return "\n".join([*text, "}", ""])
