"""Data of an invented game, in the form in which the library gives it, and the files beside it."""

import json
from pathlib import Path
from types import SimpleNamespace

from techtree.game_data import BUILDER, CENTER, DATA, FOUNDATION, GAMES, TEXTS, VILLAGERS

HALL, WALL, TRAP, HIDDEN = 5, 6, 7, 8
AGES = tuple(technology for technology, _ in GAMES["aoe2-de"].ages)
PAINT = 2


def _unit(name: str, text: int, at: list[tuple[int, int]], *, enabled: int = 0, building: int | None = None) -> object:
    parts = SimpleNamespace(tech_id=building, stack_unit_id=-1, transform_unit=0, annexes=[]) if building else None
    return SimpleNamespace(
        name=name,
        type=80 if building else 70,
        class_=27 if name == "WALL" else 3,
        language_dll_name=text,
        enabled=enabled,
        creatable=SimpleNamespace(
            train_locations=[SimpleNamespace(unit_id=place, train_time=seconds, button_id=1) for place, seconds in at],
            resource_costs=[
                SimpleNamespace(type=0, amount=50, flag=1),
                SimpleNamespace(type=4, amount=1, flag=0),
                SimpleNamespace(type=-1, amount=0, flag=0),
            ],
        ),
        building=parts,
        bird=SimpleNamespace(tasks=[SimpleNamespace(action_type=101, unit_id=TRAP)]) if name == "BUILDER" else None,
    )


def _technology(name: str, text: int, needs: list[int], place: int, *, people: int = -1) -> object:
    return SimpleNamespace(
        name=name,
        civ=people,
        full_tech_mode=0,
        language_dll_name=text,
        effect_id=0 if place == HALL else -1,
        required_techs=[*needs, -1, -1],
        required_tech_count=len(needs),
        resource_costs=[SimpleNamespace(type=3, amount=20, flag=1)] if place >= 0 else [],
        research_locations=[SimpleNamespace(location_id=place, research_time=30)],
    )


def _units(*, hall: bool) -> list[object | None]:
    units: list[object | None] = [None] * (FOUNDATION + 1)
    units[HALL] = _unit("HALL", 105, [(BUILDER, 30)], enabled=int(hall), building=-1)
    units[WALL] = _unit("WALL", 106, [(BUILDER, 5)], enabled=1, building=-1)
    units[TRAP] = _unit("TRAP", 107, [(HALL, 5)])
    units[HIDDEN] = _unit("NOBODY MAKES IT", 0, [])
    units[CENTER] = _unit("CENTER", 109, [(-1, 100)], building=-1)
    units[FOUNDATION] = _unit("CENTERX", 109, [(BUILDER, 150)], building=-1)
    units[BUILDER] = _unit("BUILDER", 118, [(CENTER, 25)])
    units[VILLAGERS[0]] = _unit("VMBAS", 183, [(CENTER, 25)], enabled=1)
    units[VILLAGERS[1]] = _unit("VFBAS", 184, [(-1, 25)], enabled=1)
    return units


def _command(kind: int, a: int, d: float = 0.0) -> object:
    return SimpleNamespace(type=kind, a=a, b=1 if kind == 2 else -1, c=-1, d=d)


def data() -> object:
    """Give the data of two civilizations. Only the first one has the Hall, and only the second one lacks Paint."""
    technologies = [_technology("unused", 0, [], -1, people=0) for _ in range(max(AGES) + 1)]
    before: list[int] = []
    for number, age in enumerate(AGES):
        technologies[age] = _technology(f"Age {number}", 200 + number, before, CENTER if number else -1)
        before = [age]
    technologies[PAINT] = _technology("Paint", 210, [AGES[0]], HALL)
    return SimpleNamespace(
        techs=technologies,
        effects=[
            SimpleNamespace(effect_commands=[_command(2, TRAP)]),
            SimpleNamespace(effect_commands=[_command(102, -1, PAINT)]),
        ],
        civs=[
            SimpleNamespace(name="GAIA", tech_tree_id=-1, team_bonus_id=-1, units=[]),
            SimpleNamespace(name="ONE", tech_tree_id=-1, team_bonus_id=-1, units=_units(hall=True)),
            SimpleNamespace(name="TWO", tech_tree_id=1, team_bonus_id=-1, units=_units(hall=False)),
        ],
    )


NAMES = {
    105: "Hall",
    106: "Wall",
    107: "Trap",
    109: "Center",
    118: "Builder",
    183: "Villager",
    184: "Villager",
    200: "Dark",
    201: "Dawn",
    202: "Day",
    203: "Dusk",
    210: "Paint",
    301: "Ones",
}


def _page(paint: str, *, unknown: bool) -> object:
    nodes = [
        {"Node ID": HALL, "Use Type": "Building", "Node Status": "ResearchedCompleted"},
        {"Node ID": PAINT, "Use Type": "Tech", "Node Status": paint},
    ]
    more = [{"Node ID": 4000, "Use Type": "Unit", "Node Status": "ResearchedCompleted"}] if unknown else []
    return {"civ_techs_buildings": nodes, "civ_techs_units": more}


def installation(folder: Path) -> Path:
    """Write all files of an installation, except that the data file holds nothing."""
    listed = [
        {"internal_name": name, "data_name": f"{name}-CIV", "name_string_id": text, "tech_tree_name": name.upper()}
        for name, text in (("Gaia", 300), ("One", 301), ("Two", 302))
    ]
    text = "// comment\n" + "".join(f'{number} "{name}"\n' for number, name in NAMES.items())
    for game in GAMES.values():
        data_folder = folder / game.folder / DATA
        (data_folder / "CivTechTrees").mkdir(parents=True)
        _ = (data_folder / "empires2_x2_p1.dat").write_bytes(b"packed")
        _ = (data_folder / "civilizations.json").write_text(json.dumps({"civilization_list": listed}))
        for name, page in (
            ("ONE", _page("NotAvailable", unknown=True)),
            ("TWO", _page("ResearchedCompleted", unknown=False)),
        ):
            _ = (data_folder / "CivTechTrees" / f"{name}.json").write_text(json.dumps(page))
        for path in game.texts:
            (folder / path).parent.mkdir(parents=True, exist_ok=True)
            _ = (folder / path).write_text(text if path.parent == TEXTS else "", encoding="utf-8")
    return folder
