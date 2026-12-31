"""What the script gives the players at the start: modifiers, pieces, and the sight of their allies."""

from crucible.battle import POPULATION, Battle, Player
from crucible.civs.load import Catalogue, load
from crucible.field import YOU, Field
from crucible.give.caps import capped
from crucible.give.commands import commands
from crucible.give.model import Change, Command, Gift
from crucible.give.scenario import add as add_commands
from crucible.give.script import GIFTS_IN_A_ROW
from crucible.give.versions import of_versions
from crucible.places import closed_to, gift_start
from scenarios.library import Scenario

# The player resource by which the game shows a player what his allies see.
_REVEAL_ALLY = 50


def _of(catalogue: Catalogue, battle: Battle, number: int, player: Player) -> list[Command]:
    found: list[Command] = []
    if battle.teams.count(player.team) > 1:
        found.append(Change(0, "cModResource", _REVEAL_ALLY, "cAttributeSet", 1))
    found += player.commands
    found += [command for effect in player.effects for command in commands(catalogue, effect)]
    if number == YOU:
        found += of_versions(catalogue, battle.pieces)
    return capped(found, player=number == YOU, population=POPULATION)


def add(scenario: Scenario, battle: Battle, field: Field) -> None:
    """Add the script that gives them. Units stand on free tiles near their player's Town Center."""
    if not (
        battle.pieces
        or any(each.effects or each.commands for each in battle.players)
        or len(set(battle.teams)) < len(battle.teams)
    ):
        return
    catalogue = load()
    gifts = {number: _of(catalogue, battle, number, each) for number, each in enumerate(battle.players, start=YOU)}
    starts: dict[int, tuple[int, int]] = {}
    for number, given in gifts.items():
        start = next(thing for thing in field.things if thing.player == number)
        count = sum(each.count for each in given if isinstance(each, Gift))
        if count:
            starts[number] = gift_start(closed_to(field, start), field.size, start, count, GIFTS_IN_A_ROW)
        else:
            starts[number] = (int(start.x), int(start.y))
    add_commands(scenario, gifts, starts)
