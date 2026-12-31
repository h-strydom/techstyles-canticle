"""Writes the XS of a match: it reads the numbers, gives the modifiers, and reads once a minute how each one does.

The file has the form of the bench's: magic, version and mark, then records of line, stage and value, and a record of
line -1 closes its stage. So `bench/result.py` reads it, and a file that is cut short gives only whole stages.
"""

from collections.abc import Iterator, Mapping
from itertools import islice

from crucible.battle import population_of
from crucible.bench.measures import AGE, ATTRIBUTE, AVAILABLE, COUNT, RESOURCE, TECH_COST, TECH_OFF, TECH_TIME
from crucible.bench.reading import MAGIC, VERSION
from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.field import YOU
from crucible.give.caps import capped
from crucible.give.commands import commands
from crucible.give.model import Command, Lasting
from crucible.give.script import Start, moves
from crucible.give.script import line as give_line
from crucible.melee.pool import Modifier, Pool
from crucible.melee.seen.plan import (
    AFTER,
    ALL_GONE,
    AT_ONCE,
    BEFORE,
    END,
    FIRST_GONE,
    KINGS_GONE,
    LATER,
    MINUTE,
    PLAY,
    Given,
    Plan,
    effects_for,
)

GIVE_AT = 5  # seconds of the game
# Seconds of the game at which the triggers act, and at which the script reads what came of it.
KINGS_FALL_AT = END * 60 + 5  # also when a second Town Center is made for those who will be razed
FIRST_FALLS_AT = KINGS_FALL_AT + 20
ALL_FALL_AT = KINGS_FALL_AT + 40
_READ_AFTER = 15  # seconds: an enemy who is out is cleared after three
_AGAIN_AFTER = 45  # seconds more: the game counts a fallen building for a while
_PER_FUNCTION = 40  # A long function is a risk that no source speaks of.


def _chunks(body: list[str]) -> list[list[str]]:
    return [body[first : first + _PER_FUNCTION] for first in range(0, len(body), _PER_FUNCTION)]


# One short function for each kind of number, so that a match with thousands of them stays a small script.
_READERS = {
    ATTRIBUTE: ("seenAttribute", "v = v + xsGetObjectAttribute(p, number, attribute, damage);"),
    RESOURCE: ("seenResource", "v = v + xsPlayerAttribute(p, number);"),
    COUNT: ("seenCount", "v = v + xsGetObjectCount(p, number);"),
    TECH_COST: ("seenTechCost", "v = v + xsGetTechAttribute(p, number, cTechCost, attribute);"),
    TECH_TIME: ("seenTechTime", "v = v + xsGetTechAttribute(p, number, cTechResearchTime, 0);"),
    TECH_OFF: ("seenTechOff", "if (xsGetTechState(number, p) == cTechStateDisabled) { v = 1.0; }"),
    AVAILABLE: ("seenAvailable", "if (xsIsObjectAvailable(number, p)) { v = 1.0; }"),
    AGE: ("seenAge", "v = v + xsPlayerAttribute(p, cAttributeCurrentAge);"),
}


def _readers(used: set[str]) -> list[str]:
    text: list[str] = []
    for name, read in (each for kind, each in _READERS.items() if kind in used):
        given = "int line = 0, int stage = 0, int p = 1, int number = 0, int attribute = 0, int damage = -1"
        text += [f"void {name}({given}) {{", "    float v = 0.0;", f"    {read}"]
        text += ["    xsWriteInt(line);", "    xsWriteInt(stage);", "    xsWriteFloat(v);", "}"]
    return text


def _numbers(found: Plan) -> list[str]:
    """Give the function that writes all numbers at a stage."""
    body: list[str] = []
    for number, read in enumerate(found.lines):
        name, _ = _READERS[read.key.kind]
        key = read.key
        rest = f"{read.player}, {key.number}, {key.attribute}, {key.damage_class or -1}"
        body.append(f"{name}({number}, stage, {rest});")
    text = _readers({each.key.kind for each in found.lines})
    parts = _chunks(body)
    for part, chunk in enumerate(parts):
        text += [f"void seenNumbersPart{part}(int stage = 0) {{", *(f"    {each}" for each in chunk), "}"]
    text += ["void seenNumbers(int stage = 0) {", "    xsCreateFile(true);"]
    text += [f"    seenNumbersPart{part}(stage);" for part in range(len(parts))]
    return [*text, *_close(), "}"]


def _close() -> list[str]:
    return ["    xsWriteInt(-1);", "    xsWriteInt(stage);", "    xsWriteFloat(0.0);", "    xsCloseFile();"]


def _play(found: Plan) -> list[str]:
    """Give the function that writes how each player is doing."""
    attributes = {
        "age": "cAttributeCurrentAge",
        "villagers": "cAttributeCivilianPopulation",
        "soldiers": "cAttributeMilitaryPopulation",
        "kills": "cAttributeKills",
        "razings": "cAttributeRazings",
    }
    text: list[str] = []
    for player in range(1, len(found.civs) + 1):
        text += [f"void seenPlay{player}(int stage = 0) {{", "    float v = 0.0;"]
        for what in PLAY:
            if what == "out":
                call = f"xsTriggerVariable({player - 1})"
            elif what.startswith("tc"):
                call = f"xsGetObjectCount({player}, {what.removeprefix('tc')})"
            elif what == "buildings":
                call = f"xsGetObjectCount({player}, cBuildingClass)"
            else:
                call = f"xsPlayerAttribute({player}, {attributes[what]})"
            text += ["    v = 0.0;", f"    v = v + {call};", f"    xsWriteInt({found.play_line(player, what)});"]
            text += ["    xsWriteInt(stage);", "    xsWriteFloat(v);"]
        text.append("}")
    text += ["void seenPlay(int stage = 0) {", "    xsCreateFile(true);"]
    text += [f"    seenPlay{player}(stage);" for player in range(1, len(found.civs) + 1)]
    return [*text, *_close(), "}"]


def _capped(
    catalogue: Catalogue, modifiers: Mapping[str, Modifier], found: Plan
) -> list[tuple[Given, tuple[Effect, ...], tuple[Effect, ...], list[Command]]]:
    """Give each modifier of the match with its commands, cut as a battle cuts all that one player has."""
    wanted = [(g, modifiers[g.id].effects * g.level) for g in found.given if not g.withheld]
    written = [(g, each, effects_for(catalogue, found, g.player, each)) for g, each in wanted]
    plain = [[c for effect in effects for c in commands(catalogue, effect)] for _, _, effects in written]
    cut: dict[int, Iterator[Command]] = {}
    for player in {g.player for g, _, _ in written}:
        his = [c for (g, _, _), each in zip(written, plain, strict=True) if g.player == player for c in each]
        cut[player] = iter(capped(his, player=player == YOU, population=population_of(player)))
    return [
        (g, each, effects, list(islice(cut[g.player], len(of))))
        for (g, each, effects), of in zip(written, plain, strict=True)
    ]


def _gifts(catalogue: Catalogue, pool: Pool, found: Plan, starts: dict[int, Start]) -> list[str]:
    """Give one function for each modifier and level, for any player, and the function that gives all of them.

    Units are made for one player at a known place, so their lines name him.
    """
    modifiers = {each.id: each for each in pool.modifiers}
    text: list[str] = []
    calls: list[str] = []
    made: set[str] = set()
    how: set[str] = set()
    units = 0
    for each, written, effects, given in _capped(catalogue, modifiers, found):
        how |= {command.how for command in given if isinstance(command, Lasting)}
        # What names a player, or what is written out for his civilization, is his alone.
        his = any(effect.do == "start_units" for effect in effects) or effects != written
        his = his or given != [command for effect in effects for command in commands(catalogue, effect)]
        name = f"seenGive_{each.id}_{each.level}" + (f"_for{each.player}" if his else "")
        calls.append(f"    {name}({each.player});")
        if name in made:
            continue
        made.add(name)
        body: list[str] = []
        for command in given:
            who = each.player if his else "p"
            body += give_line(command, who, starts[each.player], units)
            units += getattr(command, "count", 0)
        parts = _chunks(body)
        for part, chunk in enumerate(parts):
            text += [f"void {name}Part{part}(int p = 1) {{", *(f"    {one}" for one in chunk), "}"]
        text += [f"void {name}(int p = 1) {{", *(f"    {name}Part{part}(p);" for part in range(len(parts))), "}"]
    return [*moves(how), *text, "void seenGive() {", *calls, "}"]


def _difficulty(found: Plan) -> list[str]:
    text = ["void seenDifficulty(int stage = 0) {", "    float v = 0.0;", "    v = v + xsGetDifficulty();"]
    text += ["    xsCreateFile(true);", f"    xsWriteInt({found.difficulty_line()});"]
    return [*text, "    xsWriteInt(stage);", "    xsWriteFloat(v);", *_close(), "}"]


def _steps(kind: str) -> list[tuple[int, list[str]]]:
    steps = [
        (GIVE_AT, [f"seenDifficulty({BEFORE});", f"seenNumbers({BEFORE});", "seenGive();", f"seenNumbers({AT_ONCE});"]),
        (GIVE_AT + 1, [f"seenNumbers({AFTER});", 'xsChatData("Seen: the modifiers are read.");']),
    ]
    done = 'xsChatData("Seen: done. You can leave the match.");'
    if kind == "boons":
        return [*steps, (GIVE_AT + 3, [done])]
    for minute in range(1, END + 1):
        said = [f'xsChatData("Seen: minute {minute} of {END}.");'] if minute % 5 == 0 else []
        steps.append((minute * 60, [f"seenPlay({MINUTE + minute});", *said]))
    ends = [(KINGS_FALL_AT, KINGS_GONE), (FIRST_FALLS_AT, FIRST_GONE), (ALL_FALL_AT, ALL_GONE)]
    steps += [(second + _READ_AFTER, [f"seenPlay({stage});"]) for second, stage in ends]
    steps.append((ALL_FALL_AT + _READ_AFTER + _AGAIN_AFTER, [f"seenPlay({LATER});"]))
    steps[-1][1].append(done)
    return steps


def script(catalogue: Catalogue, pool: Pool, found: Plan, starts: dict[int, Start]) -> str:
    """Return the script of a match. `starts` says where each player's gifts stand."""
    text = [
        "int seenStep = 0;",
        *_difficulty(found),
        *_numbers(found),
        *_play(found),
        *_gifts(catalogue, pool, found, starts),
    ]
    text += ["rule seenRule", "    active", "    highFrequency", "{", "    int now = xsGetGameTime();"]
    text += ["    if (seenStep == 0) {", "        xsCreateFile(false);", f"        xsWriteInt({MAGIC});"]
    text += [f"        xsWriteInt({VERSION});", f"        xsWriteInt({found.mark});", "        xsCloseFile();"]
    text += ["        seenStep = 1;", "    }"]
    for place, (second, body) in enumerate(_steps(found.kind), start=1):
        text += [f"    if ((seenStep == {place}) && (now >= {second})) {{"]
        text += [f"        {each}" for each in body]
        text += [f"        seenStep = {place + 1};", "    }"]
    return "\n".join([*text, "}", ""])
