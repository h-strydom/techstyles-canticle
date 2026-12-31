"""`python -m crucible.buff_match --out FOLDER`: one match that measures the buffs of eight achievements at once.

Two Britons stand in the Castle Age with the same things. The first has the buffs, the second none. Both train a
Villager and a Monk, research Fletching and the Imperial Age and chop wood, all by themselves. The chat says for both
at which second each was done, what they have and what their lumberjack does.
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.techs import TechInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import scenario_file
from crucible.achievements.book import achievements
from crucible.battle import Battle, Player
from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.field import Field, Kind
from crucible.give.commands import commands
from crucible.give.model import Command
from crucible.match_parts import Placer
from crucible.melee import glory
from scenarios.library import Scenario, new_trigger

NAME = "canticle-crucible-buffs"
MARK = 4406
SHOWN = (
    *("two_fronts", "outmatched", "curse_breaker", "own_goal", "against_the_odds"),
    *("late_to_the_feast", "silver_tongue", "untouchable"),
)
_PLAIN = 2
_BEGIN = 5  # seconds
_SHEEP, _WORK_RATE, _AGE_IMPERIAL = 594, 13, 3
_WOOD = 1  # the player resource
_HOUSES = 3  # room for all that is trained and given
_TREES = 4

# What happens to each of them, and how the script knows that it did.
_DONE = {
    "Villager": "xsGetObjectCount({p}, cVillagerClass) > matchVillagers{p}",
    "Monk": f"xsGetObjectCount({{p}}, {UnitInfo.MONK.ID}) > matchMonks{{p}}",
    "Fletching": f"xsGetTechState({TechInfo.FLETCHING.ID}, {{p}}) == cTechStateDone",
    "Imperial": f"xsPlayerAttribute({{p}}, cAttributeCurrentAge) >= {_AGE_IMPERIAL}",
}


def _rates(lumberjacks: tuple[int, int]) -> str:
    you, plain = (f"xsGetUnitAttribute({each}, {_WORK_RATE}, -1)" for each in lumberjacks)
    return f'    xsChatData("Lumberjack rate: you " + {you} + ", plain " + {plain});\n'


def script(lumberjacks: tuple[int, int]) -> str:
    """Give the script that notes and says it all. `lumberjacks` are the numbers of the two who chop."""
    notes = "".join(
        f"int match{what}{p} = 0;\n" for what in ("Villagers", "Monks", *(f"{n}At" for n in _DONE)) for p in (1, 2)
    )
    counted = "".join(
        f"""            matchVillagers{p} = xsGetObjectCount({p}, cVillagerClass);
            matchMonks{p} = xsGetObjectCount({p}, {UnitInfo.MONK.ID});
"""
        for p in (1, 2)
    )
    watched = "".join(
        f"""        if (match{name}At{p} == 0) {{
            if ({done.format(p=p)}) {{
                match{name}At{p} = now;
            }}
        }}
"""
        for name, done in _DONE.items()
        for p in (1, 2)
    )

    def both(words: str, read: str) -> str:
        return f'    xsChatData("{words}: you " + {read.format(p=1)} + ", plain " + {read.format(p=2)});\n'

    first = (
        both("Sheep", f"xsGetObjectCount({{p}}, {_SHEEP})")
        + both(
            "Militia, then Monks at the start",
            f'xsGetObjectCount({{p}}, {UnitInfo.MILITIA.ID}) + " and " + matchMonks{{p}}',
        )
        + _rates(lumberjacks)
        + both("Wood in stock", f"xsPlayerAttribute({{p}}, {_WOOD})")
    )
    second = "".join(both(f"{name} done at second", f"match{name}At{{p}}") for name in _DONE)
    return f"""{notes}int matchNoted = 0;
int matchTurn = 0;

void matchLook() {{
    int now = xsGetGameTime();
    if (matchNoted == 0) {{
        if (now >= {_BEGIN - 2}) {{
            matchNoted = 1;
{counted}        }}
    }}
    if (matchNoted == 1) {{
{watched}    }}
}}

rule matchWatch
    active
    minInterval 1
    maxInterval 1
{{
    matchLook();
}}

rule matchSays
    active
    minInterval 10
    maxInterval 10
{{
    matchTurn = 1 - matchTurn;
    if (matchTurn == 1) {{
{first}    }} else {{
{second}    }}
}}
"""


def _buffs() -> tuple[tuple[Effect, ...], tuple[Command, ...]]:
    """Give what the achievements of this match add to a battle, though no match has shown it: this is that match."""
    chosen = [each for each in achievements() if each.id in SHOWN]
    upgrades = [
        effect
        for each in chosen
        for name, more in each.buff.upgrades.items()
        for effect in glory.upgrades()[name].effects(0, more)
    ]
    return (
        tuple(effect for each in chosen for effect in each.buff.effects),
        tuple(command for effect in upgrades for command in commands(load(), effect)),
    )


def _set_up(scenario: Scenario, field: Field) -> None:
    scenario.player_manager.players[PlayerId(_PLAIN)].set_none_ai()
    placer = Placer(scenario, field)
    begin = new_trigger(scenario, "Crucible buffs: begin")
    _ = begin.new_condition.timer(timer=_BEGIN)
    lumberjacks: list[int] = []
    for player in (1, _PLAIN):
        home = field.start(player)
        smith, _ = placer.put(player, BuildingInfo.BLACKSMITH.ID, home, 6, Kind.BLACKSMITH)
        chapel, _ = placer.put(player, BuildingInfo.MONASTERY.ID, home, 6, Kind.BARRACKS)
        _ = placer.put(player, BuildingInfo.UNIVERSITY.ID, home, 6, Kind.CASTLE)
        second, _ = placer.put(player, BuildingInfo.TOWN_CENTER.ID, home, 9, Kind.TOWN_CENTER)
        first, _ = placer.put(player, BuildingInfo.TOWN_CENTER.ID, home, 9, Kind.TOWN_CENTER)
        for _ in range(_HOUSES):
            _ = placer.put(player, BuildingInfo.HOUSE.ID, home, 9, Kind.HOUSE)
        _, camp = placer.put(player, BuildingInfo.LUMBER_CAMP.ID, home, 14, Kind.LUMBER_CAMP)
        trees = [placer.put(0, OtherInfo.TREE_OAK.ID, camp, 2, Kind.TREE)[0] for _ in range(_TREES)]
        chopper, _ = placer.put(player, UnitInfo.VILLAGER_MALE.ID, camp, 1)
        lumberjacks.append(chopper)
        _ = begin.new_effect.task_object(
            source_player=player, selected_object_ids=[chopper], location_object_reference=trees[0]
        )
        for unit, building in ((UnitInfo.VILLAGER_MALE.ID, first), (UnitInfo.MONK.ID, chapel)):
            _ = begin.new_effect.train_unit(  # pyright: ignore[reportUnknownVariableType] untyped in the parser
                source_player=player, object_list_unit_id=unit, quantity=1, selected_object_ids=[building]
            )
        for tech, building in ((TechInfo.FLETCHING.ID, smith), (TechInfo.IMPERIAL_AGE.ID, second)):
            _ = begin.new_effect.initiate_research(  # pyright: ignore[reportUnknownVariableType] untyped in the parser
                source_player=player, technology=tech, selected_object_ids=[building]
            )
    scenario.xs_manager.add_script(xs_string=script((lumberjacks[0], lumberjacks[1])))


def write(folder: Path) -> Path:
    """Write the match as a scenario."""
    give = tuple(Effect("give", stat=each, value=2000) for each in ("food", "wood", "gold"))
    same = (Effect("start_age", value=2), *give)
    effects, extra = _buffs()
    players = (Player("Britons", 1, (*same, *effects), extra), Player("Britons", 2, same))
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
