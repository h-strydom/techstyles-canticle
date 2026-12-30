"""Writes the XS of a castle match: it orders the training and the research, and writes down what came of it.

The file is that of the other matches (`reading.py`). A line is one field of one unit of one player. Nothing here was
yet seen in the game. Functions: https://ugc.aoe2.rocks/general/xs/functions/functions/
"""

from crucible.bench.castle import CastlePlan, Holder, Unit
from crucible.bench.reading import GIVE_AT, MAGIC, VERSION

# What is read of each unit of each player, in this order.
FIELDS = ("age", "available", "trained", "ordered", "state", "count", "object", "hp", "melee", "pierce", "range")
CASTLE_STAGE, TRAINED_STAGE, IMPERIAL_STAGE, RESEARCHED_STAGE, AGAIN_STAGE = 1, 2, 3, 4, 5
_STOCK = 20000
# The second, and what happens then. A Castle unit takes less than 60 seconds, a research less than 100.
_AGES = {8: (101,), 11: (102,), 78: (103,)}
_TRAIN, _RESEARCH, _AGAIN = 16, 88, 192
_STAGES = {17: CASTLE_STAGE, 75: TRAINED_STAGE, 86: IMPERIAL_STAGE, 190: RESEARCHED_STAGE, 260: AGAIN_STAGE}
_ATTRIBUTES = {"hp": "0, -1", "melee": "9, 4", "pierce": "9, 3", "range": "12, -1"}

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


def _value(field: str, n: int, slot: Slot) -> list[str]:
    holder, unit, _ = slot
    p = holder.player
    if field in _ATTRIBUTES:
        return [
            f"if (crucibleUnit{n} >= 0) {{ v = v + xsGetUnitAttribute(crucibleUnit{n}, {_ATTRIBUTES[field]}); }}",
            f"if (crucibleUnit{n} < 0) {{ v = -1.0; }}",
        ]
    if field == "object":
        return [
            f"if (crucibleUnit{n} >= 0) {{ v = v + xsGetUnitObjectId(crucibleUnit{n}); }}",
            f"if (crucibleUnit{n} < 0) {{ v = -1.0; }}",
        ]
    if field == "available":
        return [f"if (xsIsObjectAvailable({unit.base}, {p})) {{ v = 1.0; }}"]
    if field == "count":
        return [f"v = v + xsGetObjectCount({p}, {unit.base});", f"v = v + xsGetObjectCount({p}, {unit.form});"]
    said = {
        "age": f"xsPlayerAttribute({p}, cAttributeCurrentAge)",
        "trained": f"crucibleTrained{n}",
        "ordered": f"crucibleOrdered{n}",
        "state": f"xsGetTechState({unit.research}, {p})",
    }
    return [f"v = v + {said[field]};"]


def _stage(found: list[Slot], stage: int) -> list[str]:
    """Give the functions that write one stage: one for each unit of a player, and one that calls them."""
    text: list[str] = []
    for n, slot in enumerate(found):
        text += [f"void crucibleSlot{stage}_{n}() {{", "    float v = 0.0;"]
        for place, field in enumerate(FIELDS):
            text += ["    v = 0.0;", *(f"    {each}" for each in _value(field, n, slot))]
            line = n * len(FIELDS) + place
            text += [f"    xsWriteInt({line});", f"    xsWriteInt({stage});", "    xsWriteFloat(v);"]
        text.append("}")
    text += [f"void crucibleStage{stage}() {{", "    xsCreateFile(true);"]
    text += [f"    crucibleSlot{stage}_{n}();" for n in range(len(found))]
    text += ["    xsWriteInt(-1);", f"    xsWriteInt({stage});", "    xsWriteFloat(0.0);", "    xsCloseFile();", "}"]
    return text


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
