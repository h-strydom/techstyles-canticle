"""`python -m crucible.achievement_match --out FOLDER`: short matches for the buffs that no match has shown.

In each you are Britons in the Castle Age with wood for a Monastery, and the chat says every ten seconds what the game
counts: the Scout and the gold of Relics, the count of Relics that lie, are carried and are held, and the Monk with a
Relic who comes to your first Monastery. No match puts anything into a building: that closed the game (F-0060).
"""

import argparse
import math
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.terrains import TerrainId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import scenario_file, variables
from crucible.achievements.book import achievements
from crucible.battle import Battle, Player
from crucible.civs.model import Effect
from crucible.field import YOU, Field, Kind
from crucible.places import closed_to, closest_free
from scenarios.library import Scenario
from scenarios.rome import Spot, place

MARK = 4404
_CASTLE = 2
_AWAY = 8  # tiles from your Town Center
_EVERY = 10  # seconds between two lines
_POND = 8  # tiles along one side of the water of the shore match
_HELD, _RATE = 7, 191  # the player resources of the Relics held and of what each gives
_READY = (Effect("start_age", value=_CASTLE), Effect("give", stat="wood", value=1000))


def _buffs(name: str) -> tuple[Effect, ...]:
    return next(each for each in achievements() if each.id == name).buff.effects


def _near(scenario: Scenario, field: Field, units: Sequence[tuple[int, int]]) -> None:
    """Put each unit, given with its owner, on a free tile of its own near your Town Center."""
    used = closed_to(field, field.start(YOU))
    for owner, unit in units:
        spot = closest_free(used, field.size, field.start(YOU), Kind.VILLAGER, _AWAY)
        used |= set(spot.tiles())
        height = field.heights[int(spot.y) * field.size + int(spot.x)] if field.heights else 0
        _ = place(scenario, owner, unit, Spot(spot.x, spot.y, height))


def _pond(scenario: Scenario, field: Field) -> None:
    """Paint a square of water on free, flat ground near your town, with no beach, to build a Monastery against.

    No map of Crucible has water, so this asks only what the Monk does where one side of the Monastery is water.
    """
    start = field.start(YOU)
    used = closed_to(field, start)

    def free(left: int, top: int) -> bool:
        tiles = ((x, y) for x in range(left, left + _POND) for y in range(top, top + _POND))
        return all((x, y) not in used and not (field.heights and field.heights[y * field.size + x]) for x, y in tiles)

    corners = [(x, y) for x in range(field.size - _POND) for y in range(field.size - _POND)]
    corners.sort(key=lambda at: math.dist((at[0] + _POND / 2, at[1] + _POND / 2), (start.x, start.y)))
    left, top = next(at for at in corners if free(*at))
    for x in range(left, left + _POND):
        for y in range(top, top + _POND):
            scenario.map_manager.get_tile(x=x, y=y).terrain_id = TerrainId.WATER_MEDIUM


def _says(lines: Sequence[tuple[str, str]]) -> str:
    """Give the script that tells in the chat what the game counts."""
    chat = "\n".join(f'    xsChatData("{words}: " + {read});' for words, read in lines)
    return f"rule achievementSays\n    active\n    minInterval {_EVERY}\n    maxInterval {_EVERY}\n{{\n{chat}\n}}\n"


def _nothing(scenario: Scenario, field: Field) -> None:
    del scenario, field


def _monk(scenario: Scenario, field: Field) -> None:
    _near(scenario, field, ((YOU, UnitInfo.MONK_WITH_RELIC.ID),))


def _four_relics(scenario: Scenario, field: Field) -> None:
    """Two that lie free, and two Monks of yours who carry one each: one goes into a Monastery, the other stays out."""
    free = (PlayerId.GAIA, OtherInfo.RELIC.ID)
    carried = (YOU, UnitInfo.MONK_WITH_RELIC.ID)
    _near(scenario, field, (free, free, carried, carried))


@dataclass(frozen=True)
class Match:
    """One test match: its file name, what you get in it, what is added, and the rows of the chat."""

    name: str
    effects: tuple[Effect, ...]
    also: Callable[[Scenario, Field], None]
    lines: tuple[tuple[str, str], ...]


# The panel of the chat shows five rows, so no match says more than four things.
_GOLD = (
    ("Relics you hold", f"xsPlayerAttribute(1, {_HELD})"),
    ("Gold of one Relic, yours", f"xsPlayerAttribute(1, {_RATE})"),
    ("Gold of one Relic, the enemy's", f"xsPlayerAttribute(2, {_RATE})"),
    ("Your gold", "xsPlayerAttribute(1, 3)"),
)
_COUNT = (
    ("Relics you hold", f"xsPlayerAttribute(1, {_HELD})"),
    ("Relics that lie free", "crucibleRelicsFree()"),
    ("Relics that a Monk carries", "crucibleRelicsCarried()"),
    ("Relic objects the game counts as nobody's", f"xsGetObjectCount(0, {OtherInfo.RELIC.ID})"),
)

_OUTSIDE = (
    ("Relics you hold", f"xsPlayerAttribute(1, {_HELD})"),
    ("Monks of yours who carry a Relic", "crucibleRelicsCarried()"),
    ("Monk of the achievement, 2 once he has come", f"xsTriggerVariable({variables.RELIC})"),
    ("Your gold", "xsPlayerAttribute(1, 3)"),
)

MATCHES = (
    Match("canticle-crucible-gifts", (*_buffs("common_folk"), *_buffs("faithful")), _monk, _GOLD),
    Match("canticle-crucible-relic-count", (), _four_relics, _COUNT),
    Match("canticle-crucible-relic-outside", _buffs("against_the_world"), _nothing, _OUTSIDE),
    Match("canticle-crucible-relic-shore", _buffs("against_the_world"), _pond, _OUTSIDE),
)


def write(match: Match, folder: Path) -> Path:
    """Write one match as a scenario."""
    players = (Player("Britons", 1, (*_READY, *match.effects)), Player("Franks", 2))
    battle = Battle(seed=MARK, mark=MARK, players=players)
    path = folder / f"{match.name}.aoe2scenario"

    def added(scenario: Scenario, field: Field) -> None:
        match.also(scenario, field)
        scenario.xs_manager.add_script(xs_string=_says(match.lines))

    scenario_file.write(battle, path, also=added)
    return path


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    parser = argparse.ArgumentParser(prog="crucible.achievement_match", description=__doc__)
    _ = parser.add_argument("--out", type=Path, required=True, help="a folder outside the repository")
    folder = cast("Path", vars(parser.parse_args(arguments))["out"])
    folder.mkdir(parents=True, exist_ok=True)
    for match in MATCHES:
        _ = sys.stdout.write(f"Written: {write(match, folder)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
