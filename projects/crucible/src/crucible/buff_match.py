"""`python -m crucible.buff_match --out FOLDER`: one match that measures the buffs that no match has shown.

You are the only one who does anything, and nothing has to be pressed: the computer player of the game ran the other
side of the first such match, so nothing here is compared with another player. A Knight and Bodkin Arrow are ordered
without a buff, then the buffs come, then another Knight and Iron Casting. The chat says each value before and after.
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.techs import TechInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import scenario_file
from crucible.achievements.book import achievements
from crucible.battle import Battle, Player
from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.field import YOU, Field, Kind
from crucible.give.commands import commands
from crucible.give.model import Command
from crucible.give.script import line
from crucible.match_parts import Placer, says
from crucible.melee import glory
from scenarios.library import Scenario, new_trigger

NAME = "canticle-crucible-buffs-2"
MARK = 4407
SHOWN = ("two_fronts", "curse_breaker", "plain_steel")
FIRST, BUFFS, SECOND = 5, 45, 50  # seconds: the orders without a buff, the buffs, the orders with them
_SHEEP, _FOOD, _GOLD, _IMPERIAL_ROOM = 594, 0, 3, 3


def _buffs() -> tuple[Command, ...]:
    """Give what these achievements add to a battle, though no match has shown it: this is that match."""
    chosen = [each for each in achievements() if each.id in SHOWN]
    effects: list[Effect] = [effect for each in chosen for effect in each.buff.effects]
    effects += [
        effect
        for each in chosen
        for name, more in each.buff.upgrades.items()
        for effect in glory.upgrades()[name].effects(0, more)
    ]
    return tuple(command for effect in effects for command in commands(load(), effect))


def script(sheep_at: tuple[int, int]) -> str:
    """Give the script that gives the buffs at their second, notes each value and says it all.

    `sheep_at` is the tile on which a given sheep stands.
    """
    given = "".join(f"    {each}\n" for command in _buffs() for each in line(command, YOU, sheep_at, 0))
    sheep = f"xsGetObjectCount({YOU}, {_SHEEP})"
    paid = "".join(
        f"""    if (now == {order - 1}) {{
        matchFood{n} = xsPlayerAttribute({YOU}, {_FOOD});
        matchGold{n} = xsPlayerAttribute({YOU}, {_GOLD});
    }}
    if (now == {order + 2}) {{
        if (matchPaid{n} == 0) {{
            matchPaid{n} = 1;
            matchFood{n} = matchFood{n} - xsPlayerAttribute({YOU}, {_FOOD});
            matchGold{n} = matchGold{n} - xsPlayerAttribute({YOU}, {_GOLD});
        }}
    }}
"""
        for n, order in enumerate((FIRST, SECOND), start=1)
    )
    researched = "".join(
        f"""    if (match{name}At == 0) {{
        if (xsGetTechState({tech}, {YOU}) == cTechStateDone) {{
            match{name}At = now;
        }}
    }}
"""
        for name, tech in (("Bodkin", TechInfo.BODKIN_ARROW.ID), ("Casting", TechInfo.IRON_CASTING.ID))
    )
    lines = (
        ("Sheep, before and after", 'matchSheep + " and " + ' + sheep),
        ("Food and gold of the first Knight", 'matchFood1 + " and " + matchGold1'),
        ("Food and gold of the second Knight", 'matchFood2 + " and " + matchGold2'),
        ("Bodkin Arrow done at second", "matchBodkinAt"),
        ("Iron Casting done at second", "matchCastingAt"),
    )
    return f"""int matchSheep = 0;
int matchGiven = 0;
int matchPaid1 = 0;
int matchPaid2 = 0;
float matchFood1 = 0.0;
float matchGold1 = 0.0;
float matchFood2 = 0.0;
float matchGold2 = 0.0;
int matchBodkinAt = 0;
int matchCastingAt = 0;

void matchGive() {{
{given}}}

void matchLook() {{
    int now = xsGetGameTime();
    if (matchGiven == 0) {{
        if (now >= {BUFFS}) {{
            matchGiven = 1;
            matchSheep = {sheep};
            matchGive();
        }}
    }}
{paid}{researched}}}

rule matchWatch
    active
    highFrequency
{{
    matchLook();
}}

{says(lines, "matchSays", 10)}"""


def _set_up(scenario: Scenario, field: Field) -> None:
    placer = Placer(scenario, field)
    home = field.start(YOU)
    stable, _ = placer.put(YOU, BuildingInfo.STABLE.ID, home, 6, Kind.STABLE)
    smith, _ = placer.put(YOU, BuildingInfo.BLACKSMITH.ID, home, 6, Kind.BLACKSMITH)
    for _ in range(_IMPERIAL_ROOM):
        _ = placer.put(YOU, BuildingInfo.HOUSE.ID, home, 9, Kind.HOUSE)
    for second, tech in ((FIRST, TechInfo.BODKIN_ARROW.ID), (SECOND, TechInfo.IRON_CASTING.ID)):
        orders = new_trigger(scenario, f"Crucible buffs: the orders of second {second}")
        _ = orders.new_condition.timer(timer=second)
        _ = orders.new_effect.train_unit(  # pyright: ignore[reportUnknownVariableType] untyped in the parser
            source_player=YOU, object_list_unit_id=UnitInfo.KNIGHT.ID, quantity=1, selected_object_ids=[stable]
        )
        _ = orders.new_effect.initiate_research(  # pyright: ignore[reportUnknownVariableType] untyped in the parser
            source_player=YOU, technology=tech, selected_object_ids=[smith]
        )
    _, spot = placer.put(YOU, UnitInfo.VILLAGER_MALE.ID, home, 4)
    scenario.xs_manager.add_script(xs_string=script((int(spot.x), int(spot.y) + 1)))


def write(folder: Path) -> Path:
    """Write the match as a scenario."""
    give = tuple(Effect("give", stat=each, value=2000) for each in ("food", "wood", "gold"))
    players = (Player("Britons", 1, (Effect("start_age", value=2), *give)), Player("Franks", 2))
    path = folder / f"{NAME}.aoe2scenario"
    scenario_file.write(Battle(seed=MARK, mark=MARK, players=players), path, also=_set_up)
    return path


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    parser = argparse.ArgumentParser(prog="crucible.buff_match", description=__doc__)
    _ = parser.add_argument("--out", type=Path, required=True, help="a folder outside the repository")
    folder = cast("Path", vars(parser.parse_args(arguments))["out"])
    _ = sys.stdout.write(f"Written: {write(folder)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
