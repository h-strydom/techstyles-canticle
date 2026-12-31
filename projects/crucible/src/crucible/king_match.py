"""`python -m crucible.king_match write|read`: one short match that shows whether the killer of a King is told right.

A free for all of eight, the match that proves the bonus (`proofs/king-4411.json`). The enemy Kings cannot hide, as
their Town Centers are taken away and they cannot walk. Four fall, each in another way: the Franks' by your Champions
when you order them; the Goths' after half a minute by the arrows of the Persians; the Mongols' after a minute by a Keep
of the Chinese; the Celts' after a minute and a half while many Champions of yours and a few of the Turks, your ally,
hit it at once, so that it is yours. The chat also says who aimed at each last (`king_aim.py`), a check on the report.
"""

import argparse
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import (  # pyright: ignore[reportMissingTypeStubs] it has none
    ObjectAttribute,
    Operation,
)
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
MARK = 4411
PLAYERS = (
    Player("Britons", 1),
    Player("Franks", 2),
    Player("Goths", 3),
    Player("Mongols", 4),
    Player("Celts", 5),
    Player("Turks", 1),  # your ally: two that hit one King at once do not fight each other
    Player("Persians", 6),
    Player("Chinese", 7),
)
_FRANKS, _GOTHS, _MONGOLS, _CELTS, _TURKS, _PERSIANS, _CHINESE = range(2, 9)
_FALL = (_FRANKS, _GOTHS, _MONGOLS, _CELTS)
# Where each of these Kings stands, from the middle of the map in parts of its size: far from each other.
_PLACES = ((-0.18, -0.18), (0.18, -0.18), (0.18, 0.18), (-0.18, 0.18))
_YOURS, _ARCHERS = 15, 8
_MANY, _FEW = 12, 4  # at the King that two reach at once
_AWAY = 8  # tiles from the King to yours, far enough that they wait for your order
_SHOT = 4  # tiles from a King to those who shoot him
_ARROWS_COME, _KEEP_COMES, _TWO_COME = 30, 60, 90  # seconds
_READ_NOW = 200  # seconds, when the last trickle that the report must show has come


def _beside(used: set[tuple[int, int]], size: int, target: Thing, count: int, away: int) -> list[Thing]:
    """Find free tiles near something, and mark them as used."""
    found: list[Thing] = []
    for _ in range(count):
        spot = closest_free(used, size, target, Kind.MILITIA, away)
        found.append(spot)
        used |= set(spot.tiles())
    return found


def _come(trigger: Trigger, player: int, unit: int, spots: Sequence[Thing]) -> None:
    for spot in spots:
        _ = trigger.new_effect.create_object(
            object_list_unit_id=unit, source_player=player, location_x=int(spot.x), location_y=int(spot.y)
        )


def _after(scenario: Scenario, second: int, name: str) -> Trigger:
    trigger = new_trigger(scenario, f"Crucible: {name}")
    _ = trigger.new_condition.timer(timer=second)
    return trigger


def _say(scenario: Scenario, second: int, words: str) -> None:
    _ = _after(scenario, second, words).new_effect.send_chat(source_player=YOU, message=words)


def _alone(scenario: Scenario, field: Field, used: set[tuple[int, int]]) -> dict[int, Thing]:
    """Stand each King that shall fall where nothing hides him: no Town Center is left, and he cannot walk."""
    held = new_trigger(scenario, "Crucible: the Kings cannot walk")
    found: dict[int, Thing] = {}
    for player, (right, down) in zip(_FALL, _PLACES, strict=True):
        for unit in list(scenario.unit_manager.get_player_units(player)):
            if unit.unit_const == BuildingInfo.TOWN_CENTER.ID:
                scenario.unit_manager.remove_unit(unit=unit)
        _ = held.new_effect.modify_attribute(
            quantity=0,
            object_list_unit_id=KING_UNIT,
            source_player=player,
            operation=Operation.SET,
            object_attributes=ObjectAttribute.MOVEMENT_SPEED,
        )
        wanted = Thing(Kind.KING, field.size * (0.5 + right), field.size * (0.5 + down))
        spot = closest_free(used, field.size, wanted, Kind.KING, 0)
        used |= set(spot.tiles())
        king = next(u for u in scenario.unit_manager.get_player_units(player) if u.unit_const == KING_UNIT)
        king.x, king.y = spot.x, spot.y
        found[player] = spot
    return found


def _fighters(scenario: Scenario, field: Field) -> None:
    used = closed_to(field, field.start(YOU))
    kings = _alone(scenario, field, used)
    for spot in _beside(used, field.size, kings[_FRANKS], _YOURS, _AWAY):
        height = field.heights[int(spot.y) * field.size + int(spot.x)] if field.heights else 0
        _ = place(scenario, YOU, UnitInfo.CHAMPION.ID, Spot(spot.x, spot.y, height))

    arrows = _after(scenario, _ARROWS_COME, "the Persians shoot the King of the Goths")
    archers = _beside(used, field.size, kings[_GOTHS], _ARCHERS, _SHOT)
    _come(arrows, _PERSIANS, UnitInfo.ARBALESTER.ID, archers)

    keep = _after(scenario, _KEEP_COMES, "a Keep of the Chinese by the King of the Mongols")
    _come(keep, _CHINESE, BuildingInfo.KEEP.ID, _beside(used, field.size, kings[_MONGOLS], 1, _SHOT))

    both = _after(scenario, _TWO_COME, "you and the Turks reach the King of the Celts at once")
    for player, men in ((YOU, _MANY), (_TURKS, _FEW)):
        _come(both, player, UnitInfo.CHAMPION.ID, _beside(used, field.size, kings[_CELTS], men, 1))

    _say(scenario, 2, "Send your Champions onto the King of the Franks, the one they stand by.")
    _say(scenario, _READ_NOW, "Read the report now, before you leave the game: king_match read")
    kinds = (UnitInfo.CHAMPION.ID, UnitInfo.ARBALESTER.ID, BuildingInfo.KEEP.ID)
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
        said.append(f"{name}: {stock}. The game does not count this as gathered: that count rose by {rose} meanwhile.")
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
        most, second = tally.numbers.get("king_aim_most", 0), tally.numbers.get("king_aim_second", 0)
        said.append(f"{name}: the King is gone, killed by {by}. On him: {most}, of the next player {second}.")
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
