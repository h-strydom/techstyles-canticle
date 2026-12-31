"""Writes the XS that reads the numbers of a plan in the game, stage by stage.

The file is `<name of the scenario>.xsdat` in the profile folder: magic, version and mark, then records of line, stage
and value. A record of line -1 closes its stage. Functions:
https://ugc.aoe2.rocks/general/xs/functions/functions/
"""

from crucible.bench.measures import (
    AGE,
    ATTRIBUTE,
    AVAILABLE,
    COUNT,
    HEALED,
    RESOURCE,
    TECH_COST,
    TECH_OFF,
    TECH_TIME,
    WAIT,
    WATCH_STAGE,
)
from crucible.bench.plan import Line, Plan

MAGIC, VERSION = 7342, 1
GIVE_AT = 5  # The second at which the pieces are given, after the first reading.
STAGE_AT = (2, 9, 15, 21, 27)  # Before, then in each of the four ages.
AGE_UP_AT = {11: 101, 17: 102, 23: 103}  # The second, and the game's number of the age's research.
HEAL_AT = 30
WATCH_AT = HEAL_AT + WAIT
_PER_FUNCTION = 40  # A long function is a risk that no source speaks of.
HURT_IN_A_ROW = 24


def _read(line: Line, unit: int) -> list[str]:
    """Give the statements that leave the number of a line in `v`."""
    p, key = line.player, line.key
    if key.kind == ATTRIBUTE:
        call = f"xsGetObjectAttribute({p}, {key.number}, {key.attribute}, {key.damage_class or -1})"
    elif key.kind == RESOURCE:
        call = f"xsPlayerAttribute({p}, {key.number})"
    elif key.kind == AGE:
        call = f"xsPlayerAttribute({p}, cAttributeCurrentAge)"
    elif key.kind == TECH_COST:
        call = f"xsGetTechAttribute({p}, {key.number}, cTechCost, {key.attribute})"
    elif key.kind == TECH_TIME:
        call = f"xsGetTechAttribute({p}, {key.number}, cTechResearchTime, 0)"
    elif key.kind == COUNT:
        call = f"crucibleCount{unit}"
    elif key.kind == HEALED:
        call = f"xsGetUnitHitpoints(crucibleHurt{unit})"
    elif key.kind == AVAILABLE:
        return ["v = 0.0;", f"if (xsIsObjectAvailable({key.number}, {p})) {{ v = 1.0; }}"]
    elif key.kind == TECH_OFF:
        return ["v = 0.0;", f"if (xsGetTechState({key.number}, {p}) == cTechStateDisabled) {{ v = 1.0; }}"]
    else:
        raise ValueError(f"No reading for {key.kind}.")
    return ["v = 0.0;", f"v = v + {call};"]


def _readers(found: Plan, watched: bool) -> list[str]:
    """Give functions that write the numbers of one stage. `watched` takes those that only show after some time."""
    name = "crucibleWatch" if watched else "crucibleRead"
    wanted = [(n, line) for n, line in enumerate(found.lines) if (line.key.kind in (COUNT, HEALED)) == watched]
    chunks = [wanted[i : i + _PER_FUNCTION] for i in range(0, len(wanted), _PER_FUNCTION)]
    text: list[str] = []
    for part, chunk in enumerate(chunks):
        text += [f"void {name}Part{part}(int stage = 0) {{", "    float v = 0.0;"]
        for number, line in chunk:
            text += [f"    {each}" for each in _read(line, number)]
            text += [f"    xsWriteInt({number});", "    xsWriteInt(stage);", "    xsWriteFloat(v);"]
        text.append("}")
    text += [f"void {name}(int stage = 0) {{", "    xsCreateFile(true);"]
    text += [f"    {name}Part{part}(stage);" for part in range(len(chunks))]
    text += ["    xsWriteInt(-1);", "    xsWriteInt(stage);", "    xsWriteFloat(0.0);", "    xsCloseFile();", "}"]
    return text


def _hurt(found: Plan, starts: dict[int, tuple[int, int]]) -> tuple[list[str], list[str]]:
    """Make one unit for each line that watches healing, and take nearly all its hit points."""
    flags: list[str] = []
    steps: list[str] = []
    placed: dict[int, int] = {}
    for number, line in enumerate(found.lines):
        if line.key.kind != HEALED:
            continue
        y, x = divmod(placed.get(line.player, 0), HURT_IN_A_ROW)
        placed[line.player] = placed.get(line.player, 0) + 1
        left, top = starts[line.player]
        spot = f"xsVectorSet({left + 2 * x}.5, {top + 2 * y}.5, 0.0)"  # Room for all of a control.
        flags.append(f"int crucibleHurt{number} = -1;")
        steps.append(f"crucibleHurt{number} = xsCreateUnit({line.key.number}, {line.player}, {spot});")
        steps.append(f"xsSetUnitHitpoints(crucibleHurt{number}, 1.0);")
    return flags, steps


def _counts(found: Plan) -> tuple[list[str], list[str]]:
    """Count what was given before a hurt unit is made: it would be counted too, and it can kill what is counted."""
    wanted = [(n, line) for n, line in enumerate(found.lines) if line.key.kind == COUNT]
    flags = [f"int crucibleCount{n} = 0;" for n, _ in wanted]
    return flags, [f"crucibleCount{n} = xsGetObjectCount({line.player}, {line.key.number});" for n, line in wanted]


def script(found: Plan, players: tuple[int, ...], hurt_at: dict[int, tuple[int, int]]) -> str:
    """Return the script of a match of the bench. `hurt_at` is where each player's hurt units stand."""
    counted, counting = _counts(found)
    hurt, hurting = _hurt(found, hurt_at)
    flags = [*counted, *hurt]
    steps: dict[int, list[str]] = {second: [f"crucibleRead({stage});"] for stage, second in enumerate(STAGE_AT)}
    for second, technology in AGE_UP_AT.items():
        steps[second] = [f"xsResearchTechnology({technology}, true, false, {p});" for p in players]
    if found.watched:
        steps[HEAL_AT] = [*counting, *hurting]
        steps[WATCH_AT] = [f"crucibleWatch({WATCH_STAGE});"]
    text = [*flags, "int crucibleStep = 0;"]
    text += _readers(found, watched=False)
    if found.watched:
        text += _readers(found, watched=True)
    return "\n".join([*text, *timed("crucibleBench", found.mark, steps)])


def timed(name: str, mark: int, steps: dict[int, list[str]]) -> list[str]:
    """Give the rule of a match: it opens the result file, runs the statements of each second once, and says done."""
    text = [f"rule {name}", "    active", "    highFrequency", "{", "    int now = xsGetGameTime();"]
    text += ["    if (crucibleStep == 0) {", "        xsCreateFile(false);", f"        xsWriteInt({MAGIC});"]
    text += [f"        xsWriteInt({VERSION});", f"        xsWriteInt({mark});", "        xsCloseFile();"]
    text += ["        crucibleStep = 1;", "    }"]
    for place, (second, body) in enumerate(sorted(steps.items()), start=1):
        text += [f"    if ((crucibleStep == {place}) && (now >= {second})) {{"]
        text += [f"        {each}" for each in body]
        if second == max(steps):
            text.append('        xsChatData("Crucible bench: done. You can leave the match.");')
        text += [f"        crucibleStep = {place + 1};", "    }"]
    return [*text, "}", ""]
