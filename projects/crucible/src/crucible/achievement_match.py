"""`python -m crucible.achievement_match --out FOLDER`: short matches for the buffs that no match has shown.

In each you are Britons in the Castle Age with wood for a Monastery, and the chat says every ten seconds what the game
counts. The first has the Scout and the Relic gold. The other three each try one way to the Relic in your Monastery.
"""

import argparse
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import scenario_file, scenario_relic
from crucible.achievements.book import achievements
from crucible.battle import Battle, Player
from crucible.civs.model import Effect
from crucible.field import YOU, Field, Kind
from crucible.places import closed_to, closest_free
from scenarios.library import Scenario, new_trigger
from scenarios.rome import Spot, place

MARK = 4404
_CASTLE = 2
_AWAY = 8  # tiles from your Town Center
_EVERY = 10  # seconds between two lines
_HELD, _RATE = 7, 191  # the player resources of the Relics held and of what each gives
_READY = (Effect("start_age", value=_CASTLE), Effect("give", stat="wood", value=1000))


def _buffs(name: str) -> tuple[Effect, ...]:
    return next(each for each in achievements() if each.id == name).buff.effects


def _near(scenario: Scenario, field: Field, owner: int, unit: int) -> None:
    """Put one unit on a free tile near your Town Center."""
    spot = closest_free(closed_to(field, field.start(YOU)), field.size, field.start(YOU), Kind.VILLAGER, _AWAY)
    height = field.heights[int(spot.y) * field.size + int(spot.x)] if field.heights else 0
    _ = place(scenario, owner, unit, Spot(spot.x, spot.y, height))


def _says() -> str:
    """Give the script that tells in the chat what the game counts."""
    lines = (
        ("Relics you hold", f"xsPlayerAttribute(1, {_HELD})"),
        ("Relics that are nobody's", f"xsGetObjectCount(0, {OtherInfo.RELIC.ID})"),
        ("Gold of one Relic, yours", f"xsPlayerAttribute(1, {_RATE})"),
        ("Gold of one Relic, the enemy's", f"xsPlayerAttribute(2, {_RATE})"),
        ("Your gold", "xsPlayerAttribute(1, 3)"),
    )
    chat = "\n".join(f'    xsChatData("{words}: " + {read});' for words, read in lines)
    return f"rule achievementSays\n    active\n    minInterval {_EVERY}\n    maxInterval {_EVERY}\n{{\n{chat}\n}}\n"


def _resource_way() -> str:
    """Give the script that adds a held Relic as a number, once a Monastery stands."""
    return f"""rule achievementRelic
    active
    minInterval 1
    maxInterval 1
{{
    if (xsGetObjectCount(1, {BuildingInfo.MONASTERY.ID}) > 0) {{
        xsEffectAmount(cModResource, {_HELD}, cAttributeAdd, 1.0, 1);
        xsChatData("A held Relic was added as a number.");
        xsDisableSelf();
    }}
}}
"""


def _nothing(scenario: Scenario, field: Field) -> None:
    del scenario, field


def _monk(scenario: Scenario, field: Field) -> None:
    _near(scenario, field, YOU, UnitInfo.MONK_WITH_RELIC.ID)


def _garrison(unit: int) -> Callable[[Scenario, Field], None]:
    return lambda scenario, _: scenario_relic.put(scenario, unit, "Crucible test: into the Monastery")


def _as_number(scenario: Scenario, field: Field) -> None:
    del field
    scenario.xs_manager.add_script(xs_string=_resource_way())
    trigger = new_trigger(scenario, "Crucible test: what to do")
    _ = trigger.new_effect.send_chat(source_player=YOU, message="Build one Monastery and wait a minute.")


@dataclass(frozen=True)
class Match:
    """One test match: its file name, what you get in it, and what is added to the scenario."""

    name: str
    effects: tuple[Effect, ...]
    also: Callable[[Scenario, Field], None] = _nothing


MATCHES = (
    Match("canticle-crucible-gifts", (*_buffs("common_folk"), *_buffs("faithful")), _monk),
    Match("canticle-crucible-relic-garrison", (), _garrison(OtherInfo.RELIC.ID)),
    Match("canticle-crucible-relic-monk", (), _garrison(UnitInfo.MONK_WITH_RELIC.ID)),
    Match("canticle-crucible-relic-number", (), _as_number),
)


def write(match: Match, folder: Path) -> Path:
    """Write one match as a scenario."""
    players = (Player("Britons", 1, (*_READY, *match.effects)), Player("Franks", 2))
    battle = Battle(seed=MARK, mark=MARK, players=players)
    path = folder / f"{match.name}.aoe2scenario"

    def added(scenario: Scenario, field: Field) -> None:
        match.also(scenario, field)
        scenario.xs_manager.add_script(xs_string=_says())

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
