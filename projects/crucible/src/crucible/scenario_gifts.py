"""What the script gives the players at the start: modifiers, pieces, and the sight of their allies."""

from crucible.battle import Battle, Player, population_of
from crucible.civs.load import Catalogue, load
from crucible.field import YOU, Field
from crucible.give.buttons import refuse_clashes
from crucible.give.caps import capped
from crucible.give.commands import commands
from crucible.give.model import Change, Command, Gift
from crucible.give.scenario import add as add_commands
from crucible.give.take import effects_of
from crucible.give.versions import of_versions
from crucible.places import closed_to, gift_spots
from scenarios.library import Scenario

# The player resource by which the game shows a player what his allies see.
_REVEAL_ALLY = 50


def _of(catalogue: Catalogue, battle: Battle, number: int, player: Player) -> list[Command]:
    found: list[Command] = []
    if battle.teams.count(player.team) > 1:
        found.append(Change(0, "cModResource", _REVEAL_ALLY, "cAttributeSet", 1))
    found += player.commands
    pieces = battle.pieces if number == YOU else ()
    # Everything that this player is let train, from his modifiers and his pieces together.
    refuse_clashes(
        catalogue,
        [*player.effects, *(e for key, version in pieces for e in effects_of(catalogue.piece(key), version))],
    )
    found += [command for effect in player.effects for command in commands(catalogue, effect)]
    if number == YOU:
        found += of_versions(catalogue, battle.pieces)
    return capped(found, player=number == YOU, population=population_of(number))


def given(battle: Battle, field: Field) -> tuple[dict[int, list[Command]], dict[int, list[tuple[int, int]]]]:
    """Give what the script does for each player, and the tiles on which what he is given stands."""
    catalogue = load()
    gifts = {number: _of(catalogue, battle, number, each) for number, each in enumerate(battle.players, start=YOU)}
    spots: dict[int, list[tuple[int, int]]] = {}
    for number, commands_of in gifts.items():
        start = next(thing for thing in field.things if thing.player == number)
        count = sum(each.count for each in commands_of if isinstance(each, Gift))
        spots[number] = gift_spots(closed_to(field, start), field.size, start, count)
    return gifts, spots


def add(scenario: Scenario, battle: Battle, field: Field) -> None:
    """Add the script that gives them. Units stand on free tiles near their player's Town Center."""
    if not (
        battle.pieces
        or any(each.effects or each.commands for each in battle.players)
        or len(set(battle.teams)) < len(battle.teams)
    ):
        return
    add_commands(scenario, *given(battle, field))
