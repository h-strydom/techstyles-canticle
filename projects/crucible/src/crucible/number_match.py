"""`python -m crucible.number_match write --out FOLDER | read FILE`: one match that shows four numbers of a battle.

Everything runs by itself. Your Champions raze a House of the Franks, your Castle trains a Longbowman, your Monks
convert three of their Villagers, and they are in the Imperial Age while you stay in the Castle Age. So each number is
read once as a feat of an achievement counts it and once as it does not.
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import report, scenario_file
from crucible.battle import Battle, Player
from crucible.civs.model import Effect
from crucible.field import YOU, Field, Kind
from crucible.match_parts import Placer, says
from scenarios.library import Scenario, new_trigger

NAME = "canticle-crucible-numbers"
MARK = 4405
FRANKS = 2
NUMBERS = ("buildings_lost", "most_unique_units", "age", "conversions")
# What the report must say, yours first.
EXPECTED = ((0, 1, 2, 3), (1, 0, 3, 0))
_BEGIN = 5  # seconds
_PAIRS = 3
_APART = 22  # tiles from your town, so that no arrow of yours reaches what is theirs
_LINES = (
    ("Buildings lost", "cAttributeRazedByOthers"),
    ("Conversions", "cAttributeConversions"),
    ("Age", "cAttributeCurrentAge"),
)


def _script() -> str:
    lines = [
        (words, f'"you " + xsPlayerAttribute(1, {of}) + ", Franks " + xsPlayerAttribute(2, {of})')
        for words, of in _LINES
    ]
    held = ("Longbowmen you hold", f"xsGetObjectCount(1, {UnitInfo.LONGBOWMAN.ID})")
    return says((*lines, held), "numbersSay", 15)


def _set_up(scenario: Scenario, field: Field) -> None:
    scenario.player_manager.players[PlayerId(FRANKS)].set_none_ai()
    placer = Placer(scenario, field)
    home = field.start(YOU)
    castle, _ = placer.put(YOU, BuildingInfo.CASTLE.ID, home, 6, Kind.CASTLE)
    house, at = placer.put(FRANKS, BuildingInfo.HOUSE.ID, home, _APART, Kind.HOUSE)
    champions = [placer.put(YOU, UnitInfo.CHAMPION.ID, at, 3)[0] for _ in range(_PAIRS)]
    first, chapel = placer.put(FRANKS, UnitInfo.VILLAGER_MALE.ID, home, _APART + 14)
    villagers = [first, *(placer.put(FRANKS, UnitInfo.VILLAGER_MALE.ID, chapel, 1)[0] for _ in range(_PAIRS - 1))]
    monks = [placer.put(YOU, UnitInfo.MONK.ID, chapel, 4)[0] for _ in range(_PAIRS)]

    begin = new_trigger(scenario, "Crucible numbers: begin")
    _ = begin.new_condition.timer(timer=_BEGIN)
    for champion in champions:
        _ = begin.new_effect.task_object(
            source_player=YOU, selected_object_ids=[champion], location_object_reference=house
        )
    for monk, villager in zip(monks, villagers, strict=True):
        _ = begin.new_effect.task_object(
            source_player=YOU, selected_object_ids=[monk], location_object_reference=villager
        )
    _ = begin.new_effect.train_unit(  # pyright: ignore[reportUnknownVariableType] untyped in the parser
        source_player=YOU,
        object_list_unit_id=UnitInfo.LONGBOWMAN.ID,
        quantity=1,
        selected_object_ids=[castle],
    )
    scenario.xs_manager.add_script(xs_string=_script())


def write(folder: Path) -> Path:
    """Write the match as a scenario."""
    give = tuple(Effect("give", stat=each, value=1000) for each in ("food", "wood", "gold"))
    players = (
        Player("Britons", 1, (Effect("start_age", value=2), *give)),
        Player("Franks", 2, (Effect("start_age", value=3),)),
    )
    path = folder / f"{NAME}.aoe2scenario"
    scenario_file.write(Battle(seed=MARK, mark=MARK, players=players), path, also=_set_up)
    return path


def read(content: bytes) -> list[str]:
    """Say for each number what the report of the match holds, and whether it is what was to be seen."""
    found = report.read(content, MARK)
    if not found.players:
        return ["The file holds no report of this match."]
    said: list[str] = []
    for place, name in enumerate(NUMBERS):
        you, them = (player.numbers.get(name) for player in found.players[:2])
        right = (you, them) == (EXPECTED[0][place], EXPECTED[1][place])
        said.append(f"{name}: you {you}, Franks {them}: {'as expected' if right else 'NOT as expected'}")
    return said


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    parser = argparse.ArgumentParser(prog="crucible.number_match", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    _ = commands.add_parser("write").add_argument("--out", type=Path, required=True)
    _ = commands.add_parser("read").add_argument("file", type=Path)
    given = vars(parser.parse_args(arguments))
    if given["command"] == "write":
        _ = sys.stdout.write(f"Written: {write(cast('Path', given['out']))}\n")
    else:
        _ = sys.stdout.write("\n".join(read(cast("Path", given["file"]).read_bytes())) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
