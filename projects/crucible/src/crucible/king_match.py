"""`python -m crucible.king_match write|read`: one short match that shows whether the killer of a King is told right.

A free for all of four. Your Champions wait beside the Franks' King. After half a minute the Mongols, a computer
player, get Champions beside the Goths' King. The bonus is on, though no match has shown it yet: this is that match.
"""

import argparse
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import game_folder, report, scenario_file
from crucible.battle import Battle, Player
from crucible.field import YOU, Field, Kind, Thing
from crucible.goals import KING
from crucible.melee import pool
from crucible.places import closed_to, closest_free
from crucible.report_numbers import KILLER
from scenarios.library import Scenario, new_trigger
from scenarios.rome import Spot, place

NAME = "canticle-crucible-king"
MARK = 4410
PLAYERS = (Player("Britons", 1), Player("Franks", 2), Player("Goths", 3), Player("Mongols", 4))
_FRANKS, _GOTHS, _MONGOLS = 2, 3, 4
_YOURS, _THEIRS = 15, 10  # Champions
_AWAY = 8  # tiles from the King to yours, far enough that they wait for your order
_THEY_COME = 30  # seconds


def _beside(field: Field, owner: int, count: int, away: int) -> list[Thing]:
    """Find free tiles near the King of a player."""
    king = next(each for each in field.things if each.kind is Kind.KING and each.player == owner)
    used = closed_to(field, field.start(owner))
    found: list[Thing] = []
    for _ in range(count):
        spot = closest_free(used, field.size, king, Kind.MILITIA, away)
        found.append(spot)
        used |= set(spot.tiles())
    return found


def _fighters(scenario: Scenario, field: Field) -> None:
    for spot in _beside(field, _FRANKS, _YOURS, _AWAY):
        height = field.heights[int(spot.y) * field.size + int(spot.x)] if field.heights else 0
        _ = place(scenario, YOU, UnitInfo.CHAMPION.ID, Spot(spot.x, spot.y, height))
    trigger = new_trigger(scenario, "Crucible: the Mongols reach the King of the Goths")
    _ = trigger.new_condition.timer(timer=_THEY_COME)
    for spot in _beside(field, _GOTHS, _THEIRS, 1):
        _ = trigger.new_effect.create_object(
            object_list_unit_id=UnitInfo.CHAMPION.ID,
            source_player=_MONGOLS,
            location_x=int(spot.x),
            location_y=int(spot.y),
        )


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
