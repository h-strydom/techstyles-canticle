"""`python -m crucible.king_match write|read`: one short match that shows whether the killer of a King is told right.

A free for all of six. The bonus is on, though no match has shown it yet: this is that match. Four Kings fall, each in
another way: the Franks' by your Champions when you order them; the Goths' after half a minute by the Champions of the
Mongols, a computer player; the Mongols' after a minute by the arrows of your new Town Center; the Celts' after a
minute and a half while your Champions and those of the Turks hit it at once. The chat also says who aimed at each
last (`king_aim.py`), the second way to know a killer.
"""

import argparse
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import game_folder, king_aim, report, scenario_file
from crucible.battle import Battle, Player
from crucible.field import YOU, Field, Kind, Thing
from crucible.goals import KING
from crucible.king import KING as KING_UNIT
from crucible.melee import pool
from crucible.places import closed_to, closest_free
from crucible.report_numbers import KILLER
from scenarios.library import Scenario, Trigger, new_trigger
from scenarios.rome import Spot, place

NAME = "canticle-crucible-king"
MARK = 4410
PLAYERS = (
    Player("Britons", 1),
    Player("Franks", 2),
    Player("Goths", 3),
    Player("Mongols", 4),
    Player("Celts", 5),
    Player("Turks", 6),
)
_FRANKS, _GOTHS, _MONGOLS, _CELTS, _TURKS = 2, 3, 4, 5, 6
_YOURS, _THEIRS, _BOTH = 15, 10, 8  # Champions
_AWAY = 8  # tiles from the King to yours, far enough that they wait for your order
_THEY_COME, _TOWER_COMES, _TWO_COME = 30, 60, 90  # seconds
_VILLAGERS = 10  # in the new Town Center, which shoots only with somebody inside
_RANGE = 3  # tiles from the moved King to the new Town Center, at least


def _beside(used: set[tuple[int, int]], size: int, target: Thing, count: int, away: int) -> list[Thing]:
    """Find free tiles near something, and mark them as used."""
    found: list[Thing] = []
    for _ in range(count):
        spot = closest_free(used, size, target, Kind.MILITIA, away)
        found.append(spot)
        used |= set(spot.tiles())
    return found


def _come(trigger: Trigger, player: int, spots: Sequence[Thing]) -> None:
    for spot in spots:
        _ = trigger.new_effect.create_object(
            object_list_unit_id=UnitInfo.CHAMPION.ID,
            source_player=player,
            location_x=int(spot.x),
            location_y=int(spot.y),
        )


def _after(scenario: Scenario, second: int, name: str) -> Trigger:
    trigger = new_trigger(scenario, f"Crucible: {name}")
    _ = trigger.new_condition.timer(timer=second)
    return trigger


def _fighters(scenario: Scenario, field: Field) -> None:
    kings = {each.player: each for each in field.things if each.kind is Kind.KING}
    used = closed_to(field, field.start(YOU))
    for spot in _beside(used, field.size, kings[_FRANKS], _YOURS, _AWAY):
        height = field.heights[int(spot.y) * field.size + int(spot.x)] if field.heights else 0
        _ = place(scenario, YOU, UnitInfo.CHAMPION.ID, Spot(spot.x, spot.y, height))
    goths = _after(scenario, _THEY_COME, "the Mongols reach the King of the Goths")
    _come(goths, _MONGOLS, _beside(used, field.size, kings[_GOTHS], _THEIRS, 1))

    # The King of the Mongols waits in the middle of the map, away from his own town, for the arrows.
    middle = Thing(Kind.KING, field.size / 2, field.size / 2)
    alone = closest_free(used, field.size, middle, Kind.KING, 0)
    used |= set(alone.tiles())
    king = next(u for u in scenario.unit_manager.get_player_units(_MONGOLS) if u.unit_const == KING_UNIT)
    king.x, king.y = alone.x, alone.y
    tower = closest_free(used, field.size, alone, Kind.TOWN_CENTER, _RANGE)
    used |= set(tower.tiles())
    built = _after(scenario, _TOWER_COMES, "your Town Center by the King of the Mongols")
    _ = built.new_effect.create_object(
        object_list_unit_id=BuildingInfo.TOWN_CENTER.ID,
        source_player=YOU,
        location_x=int(tower.x),
        location_y=int(tower.y),
    )
    manned = _after(scenario, _TOWER_COMES + 1, "Villagers in your new Town Center")
    xs, ys = [x for x, _ in tower.tiles()], [y for _, y in tower.tiles()]
    for _ in range(_VILLAGERS):
        _ = manned.new_effect.create_garrisoned_object(
            object_list_unit_id=UnitInfo.VILLAGER_MALE.ID,
            source_player=YOU,
            area_x1=min(xs),
            area_y1=min(ys),
            area_x2=max(xs),
            area_y2=max(ys),
        )

    celts = _after(scenario, _TWO_COME, "you and the Turks reach the King of the Celts at once")
    _come(celts, YOU, _beside(used, field.size, kings[_CELTS], _BOTH, 1))
    _come(celts, _TURKS, _beside(used, field.size, kings[_CELTS], _BOTH, 1))
    kinds = (UnitInfo.CHAMPION.ID, BuildingInfo.TOWN_CENTER.ID)
    scenario.xs_manager.add_script(xs_string=king_aim.script(len(PLAYERS), kinds))


def write(profile: game_folder.Profile) -> Path:
    """Put the match into the game, and take away the report of an earlier one."""
    bonus = pool.load().king_bonus
    assert bonus  # the data ships it
    battle = Battle(seed=MARK, mark=MARK, players=PLAYERS, goal=KING.id, king_bonus=bonus)
    profile.report(NAME).unlink(missing_ok=True)
    scenario_file.write(battle, profile.scenario(NAME), also=_fighters)
    return profile.scenario(NAME)


def _did(name: str, numbers: Mapping[str, int]) -> list[str]:
    """Say what a player's numbers hold of the taking of Kings, and of what the goal cleared away."""
    said: list[str] = []
    if "kills" in numbers:
        kills = f"{numbers['kills']} kills, {numbers.get('kills_cleared', 0)} of them cleared away by the goal"
        razings = f"{numbers.get('razings', 0)} razings, {numbers.get('razings_cleared', 0)} of them cleared away"
        said.append(f"{name}: {kills}; {razings}.")
    if "population_limit" in numbers:
        trickle = numbers.get("king_trickle", 0)
        said.append(f"{name}: limit of population {numbers['population_limit']}, trickle so far {trickle} of each.")
    if "king_stock_after" in numbers:
        before, after = numbers.get("king_stock_before", 0), numbers["king_stock_after"]
        rose = numbers.get("king_gathered_after", 0) - numbers.get("king_gathered_before", 0)
        stock = f"{before} in stock before, {after} after, so {after - before} more"
        said.append(f"{name}: {stock}. What counts as gathered rose by {rose} meanwhile.")
    return said


def read(profile: game_folder.Profile) -> list[str]:
    """Say what the game told about the Kings."""
    try:
        content = profile.report(NAME).read_bytes()
    except FileNotFoundError:
        return ["No report yet. Start the match in the game first."]
    found = report.read(content, MARK)
    if not found.players:
        return ["The report cannot be read. Read it again a few seconds later."]
    names = ("you", *(each.civ for each in PLAYERS[1:]))
    said = [f"Game second {found.second}."]
    for name, tally in zip(names[1:], found.players[1:], strict=False):
        killer = tally.numbers.get(KILLER)
        if killer is None:
            said.append(f"{name}: the King stands.")
            continue
        by = names[killer - 1] if killer else "nobody"
        said.append(f"{name}: the King is gone, killed by {by}.")
    for name, tally in zip(names, found.players, strict=False):
        said += _did(name, tally.numbers)
    return said


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    parser = argparse.ArgumentParser(prog="crucible.king_match", description=__doc__)
    _ = parser.add_argument("what", choices=("write", "read"))
    _ = parser.add_argument("--profile", type=Path, help="the folder of the player: Games/.../<a long number>")
    found = vars(parser.parse_args(arguments))
    try:
        profile = game_folder.find(cast("Path | None", found["profile"]))
    except game_folder.NoGameError as error:
        _ = sys.stdout.write(f"{error}\n")
        return 2
    if found["what"] == "read":
        said = read(profile)
    else:
        written = write(profile)
        said = [profile.taken, f"Written: {written.name}. Open Single Player, Scenario, pick {NAME} and start it."]
    _ = sys.stdout.write("\n".join(said) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
