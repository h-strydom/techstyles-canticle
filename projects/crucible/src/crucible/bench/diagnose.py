"""One match that tries several ways side by side to bring a borrowed Castle unit, after the first ways did nothing.

In the first battle the own unit's button stayed, dark, in the place where the borrowed one would stand, and the
research of the Elite form was not there. Player 1 is the person at the game and looks at his Castle when the chat
says so. Player 2 (the Britons with their own unit) and player 3 (the Goths with theirs) show that the orders of the
script work at all. Nothing is judged and no proof is written: `read` shows what was read.
"""

from dataclasses import dataclass
from pathlib import Path

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.bench.reading import timed
from crucible.bench.result import Values
from crucible.bench.scenario import field
from crucible.civs.load import Catalogue
from crucible.civs.model import Elite
from crucible.give import elite
from crucible.give.commands import commands
from crucible.give.model import Change, Command
from crucible.give.scenario import add as add_pieces
from crucible.give.take import REMOVED, effects_of
from scenarios.library import saved

KIND = "diagnose"
_CASTLE = 82
_OWN = "britons/longbowman"
_GIVE_AT = 5
_UPGRADE = 3  # The number of this effect in the data of the game.
FIELDS = ("castle", "available", "count", "queued", "ordered", "researched", "state", "hp", "elite_hp")


@dataclass(frozen=True)
class Row:
    """One unit of one player, and the way it is tried. `button` 0 leaves the game's own."""

    player: int
    name: str
    piece: str
    way: str
    button: int = 0


ROWS = (
    Row(1, "Huskarl", "goths/huskarl", "unit on button 4; Elite: tech state 1 then 2, at Castle button 6", 4),
    Row(1, "Tarkan", "huns/tarkan", "unit on its own button 1; Elite: tech state 2 alone"),
    Row(1, "Ratha", "bengalis/ratha", "unit on button 9; Elite: by the upgrades, no research", 9),
    Row(1, "Konnik", "bulgarians/konnik", "unit on button 10; Elite: xsResearchTechnology, forced", 10),
    Row(2, "Longbowman", _OWN, "control: Britons with their own unit"),
    Row(3, "Goth Huskarl", "goths/huskarl", "control: Goths with their own unit"),
)

# The second, and what the chat says then. The person at the game looks at his Castle after each.
MARKS = {
    16: "LOOK A: Castle Age. Which buttons has the Castle? Huskarl 4, Ratha 9, Konnik 10, Tarkan 1",
    70: "LOOK B: Longbowman taken from button 1 by cTrainLocation -1. Is it gone? Is Tarkan there?",
    100: "LOOK C: now also cTrainButton 0 on the Longbowman. Any change on button 1?",
    136: "LOOK D: Imperial Age. Elite buttons? Huskarl Elite should be on button 6",
}
_STAGES = {68: 1, 98: 2, 134: 3, 170: 4, 290: 5, 330: 6}
_TRAIN, _RESEARCH, _TRAIN_AGAIN, _DONE = 40, 172, 292, 332


def _elite_of(catalogue: Catalogue, row: Row) -> tuple[Elite, int, int]:
    """Give what the data says about the unit, its number and that of its Elite form."""
    trained = next(each for each in catalogue.piece(row.piece).versions["normal"] if each.do == "train")
    found = catalogue.elite_of(trained.on)
    assert found  # every row is a unit with an Elite form
    base = found.units[0]
    form = next(second for kind, first, second, *_ in found.does if first == base and kind == _UPGRADE)
    return found, base, form


def _gifts(catalogue: Catalogue) -> list[Command]:
    """Give player 1 what a battle gives him, and the units of the other ways."""
    removal = effects_of(catalogue.piece(_OWN), REMOVED)
    found: list[Command] = [c for effect in removal for c in commands(catalogue, effect)]
    for row in ROWS:
        if row.player != 1:
            continue
        unit, base, _ = _elite_of(catalogue, row)
        found += [c for c in elite.given(unit) if c.effect == "cEnableObject"]
        if row.button:
            found.append(Change(2, "cSetAttribute", base, "cTrainButton", row.button))
    return found


def _ways_of_the_elite(catalogue: Catalogue) -> list[str]:
    """Give the statements of the Imperial Age, one way for each unit of player 1."""
    (husk, *_), (tark, *_), (ratha, *_), (konnik, *_) = (_elite_of(catalogue, row) for row in ROWS[:4])
    upgrades = [c for c in elite.given(ratha, elite.BY_ITSELF) if c.effect == "cUpgradeUnit"]
    return [
        f"xsEffectAmount(cModifyTech, {husk.research}, cAttrSetLocation, {_CASTLE}, 1);",
        f"xsEffectAmount(cModifyTech, {husk.research}, cAttrSetButton, 6, 1);",
        f"xsEffectAmount(cModifyTech, {husk.research}, cAttrSetState, 1, 1);",
        f"xsEffectAmount(cModifyTech, {husk.research}, cAttrSetState, 2, 1);",
        f"xsEffectAmount(cModifyTech, {tark.research}, cAttrSetState, 2, 1);",
        *(f"xsEffectAmount(cUpgradeUnit, {c.target}, {c.what}, 0, 1);" for c in upgrades),
        f"crucibleForced = xsResearchTechnology({konnik.research}, true, false, 1);",
    ]


def _read(catalogue: Catalogue, stage: int) -> list[str]:
    text = [f"void crucibleStage{stage}() {{", "    xsCreateFile(true);"]
    for n, row in enumerate(ROWS):
        unit, base, form = _elite_of(catalogue, row)
        call = f"{n * len(FIELDS)}, {stage}, {row.player}, {base}, {form}, {unit.research}"
        text.append(f"    crucibleRow({call}, crucibleOrdered{n}, crucibleResearched{n});")
    text += ["    xsWriteInt(-1);", f"    xsWriteInt({stage});", "    xsWriteFloat(0.0);", "    xsCloseFile();"]
    # The chat tells the person what the script sees of his own units.
    for row in ROWS[:4]:
        unit, base, _ = _elite_of(catalogue, row)
        text.append(f'    xsChatData("{row.name}: units %d", xsGetObjectCount(1, {base}));')
        text.append(f'    xsChatData("{row.name}: Elite tech state %d", xsGetTechState({unit.research}, 1));')
    return [*text, "}"]


_ROW = """int crucibleCastle(int p = 1) {
    int found = xsGetPlayerUnitIds(p, 82, -1);
    if (xsArrayGetSize(found) > 0) {
        return (xsArrayGetInt(found, 0));
    }
    return (-1);
}
void crucibleNumber(int line = 0, int stage = 0, float value = 0.0) {
    xsWriteInt(line);
    xsWriteInt(stage);
    xsWriteFloat(value);
}
void crucibleRow(int line = 0, int stage = 0, int p = 1, int kind = 0, int elite = 0, int tech = 0,
    int ordered = 0, int researched = 0) {
    float v = 0.0;
    v = v + crucibleCastle(p);
    crucibleNumber(line, stage, v);
    v = 0.0;
    if (xsIsObjectAvailable(kind, p)) { v = 1.0; }
    crucibleNumber(line + 1, stage, v);
    v = 0.0;
    v = v + xsGetObjectCount(p, kind);
    crucibleNumber(line + 2, stage, v);
    v = 0.0;
    v = v + xsGetObjectCountTotal(p, kind);
    crucibleNumber(line + 3, stage, v);
    v = 0.0;
    v = v + ordered;
    crucibleNumber(line + 4, stage, v);
    v = 0.0;
    v = v + researched;
    crucibleNumber(line + 5, stage, v);
    v = 0.0;
    v = v + xsGetTechState(tech, p);
    crucibleNumber(line + 6, stage, v);
    v = 0.0;
    v = v + xsGetObjectAttribute(p, kind, 0, -1);
    crucibleNumber(line + 7, stage, v);
    v = 0.0;
    v = v + xsGetObjectAttribute(p, elite, 0, -1);
    crucibleNumber(line + 8, stage, v);
}"""


def script(catalogue: Catalogue, mark: int) -> str:
    """Return the script of the match, without the gifts."""
    flags = [f"int crucibleOrdered{n} = 0;\nint crucibleResearched{n} = 0;" for n in range(len(ROWS))]
    text = [*flags, "bool crucibleForced = false;", "int crucibleStep = 0;", _ROW]
    for stage in _STAGES.values():
        text += _read(catalogue, stage)
    train: list[str] = []
    research: list[str] = []
    for n, row in enumerate(ROWS):
        unit, base, _ = _elite_of(catalogue, row)
        train.append(f"if (xsTrainObject(crucibleCastle({row.player}), {base}, 1)) {{ crucibleOrdered{n} = 1; }}")
        if (row.player, row.name) not in ((1, "Ratha"), (1, "Konnik")):  # their Elite form comes without one
            call = f"xsInitiateResearch(crucibleCastle({row.player}), {unit.research})"
            research.append(f"if ({call}) {{ crucibleResearched{n} = 1; }}")
    longbow = _elite_of(catalogue, ROWS[4])[1]
    steps: dict[int, list[str]] = {second: [f'xsChatData("{said}");'] for second, said in MARKS.items()}
    for second, technology in {8: 101, 11: 102, 130: 103}.items():
        steps[second] = [f"xsResearchTechnology({technology}, true, false, {p});" for p in (1, 2, 3)]
    steps[6] = [
        f"xsEffectAmount(cModResource, cAttribute{each}, cAttributeSet, 20000, {p});"
        for p in (1, 2, 3)
        for each in ("Food", "Wood", "Stone", "Gold")
    ]
    steps[_TRAIN] = train
    steps[70].insert(0, f"xsEffectAmount(cSetAttribute, {longbow}, cTrainLocation, -1, 1);")
    steps[100].insert(0, f"xsEffectAmount(cSetAttribute, {longbow}, cTrainButton, 0, 1);")
    steps[132] = _ways_of_the_elite(catalogue)
    steps[_RESEARCH] = research
    steps[_TRAIN_AGAIN] = train
    for second, stage in _STAGES.items():
        steps.setdefault(second, []).append(f"crucibleStage{stage}();")
    steps[_DONE] = []  # the rule says that the match is done
    return "\n".join([*text, *timed("crucibleDiagnose", mark, steps)])


def write(catalogue: Catalogue, path: Path, mark: int) -> None:
    """Save the scenario of the match."""
    scenario = field(3, {1: "BRITONS", 2: "BRITONS", 3: "GOTHS"}, "BRITONS", friendly=True)
    assert BuildingInfo.CASTLE.ID == _CASTLE  # every square of the field has one
    add_pieces(scenario, {1: _gifts(catalogue)}, {1: (4, 4)}, _GIVE_AT)
    scenario.xs_manager.add_script(xs_string=script(catalogue, mark))
    saved(scenario, path)


def show(values: Values) -> list[str]:
    """Give what was read, one line for each number of each unit, stage by stage."""
    said: list[str] = []
    for n, row in enumerate(ROWS):
        said.append(f"player {row.player} {row.name} ({row.way})")
        for place, name in enumerate(FIELDS):
            found = [values.get((n * len(FIELDS) + place, stage)) for stage in _STAGES.values()]
            said.append(f"  {name:<10} " + " ".join("-" if v is None else f"{v:g}" for v in found))
    return said
