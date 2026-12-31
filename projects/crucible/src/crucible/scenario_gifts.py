"""What the script gives the players at the start: modifiers, pieces, and the sight of their allies."""

from AoE2ScenarioParser.datasets.other import OtherInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.battle import Battle, Player, population_of
from crucible.civs.load import Catalogue, load
from crucible.field import YOU, Field, Kind
from crucible.give import elite
from crucible.give.buttons import refuse_clashes
from crucible.give.caps import capped
from crucible.give.commands import commands
from crucible.give.floor import floored
from crucible.give.model import Change, Command, Gift
from crucible.give.scenario import add as add_commands
from crucible.give.take import effects_of
from crucible.give.team import shared
from crucible.give.versions import of_versions
from crucible.places import closed_to, closest_free, gift_spots
from scenarios.library import Scenario

# The player resource by which the game shows a player what his allies see.
_REVEAL_ALLY = 50
_RELICS_AWAY = 8  # tiles from the Town Center, clear of where the gifts stand


def _raises_a_research(command: Command) -> bool:
    return isinstance(command, Change) and command.effect == "cModifyTech" and command.what.startswith("cAttrAdd")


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
    for each in player.effects:  # a research that your Civs opened for a borrowed unit would undo the switch-off
        if each.do == "no_elite" and (form := catalogue.elite_of(each.on)):
            found = elite.never(found, form)
    found.sort(key=lambda each: not _raises_a_research(each))  # so that every discount reaches what it adds
    if number == YOU:
        found += of_versions(catalogue, battle.pieces)
    return capped(found, player=number == YOU, population=population_of(number))


def given(battle: Battle, field: Field) -> tuple[dict[int, list[Command]], dict[int, list[tuple[int, int]]]]:
    """Give what the script does for each player, and the tiles on which what he is given stands."""
    gifts = gifts_of(load(), battle)
    spots: dict[int, list[tuple[int, int]]] = {}
    for number, commands_of in gifts.items():
        start = next(thing for thing in field.things if thing.player == number)
        count = sum(each.count for each in commands_of if isinstance(each, Gift))
        spots[number] = gift_spots(closed_to(field, start), field.size, start, count)
    return gifts, spots


def gifts_of(catalogue: Catalogue, battle: Battle) -> dict[int, list[Command]]:
    """Give the commands of each player, with what he has of his allies."""
    own = {number: _of(catalogue, battle, number, each) for number, each in enumerate(battle.players, start=YOU)}
    # Again, as what an ally shares comes on top of what was already cut.
    found: dict[int, list[Command]] = {}
    for number, commands_of in shared(own, battle.teams).items():
        player = number == YOU
        cut = capped(commands_of, player=player, population=population_of(number))
        civ, team = battle.players[number - YOU].civ, team_of(battle, number)
        found[number] = floored(catalogue, cut, civ, team, player=player)
    return found


def team_of(battle: Battle, number: int) -> list[str]:
    """Name the civilizations of a player's team, his own among them."""
    mine = battle.teams[number - YOU]
    return [each.civ for each, team in zip(battle.players, battle.teams, strict=True) if team == mine]


def add(scenario: Scenario, battle: Battle, field: Field) -> None:
    """Add the script that gives them. Units stand on free tiles near their player's Town Center."""
    if not (
        battle.pieces
        or any(each.effects or each.commands for each in battle.players)
        or len(set(battle.teams)) < len(battle.teams)
    ):
        return
    add_commands(scenario, *given(battle, field))
    _relics(scenario, battle, field)


def _relics(scenario: Scenario, battle: Battle, field: Field) -> None:
    """Lay the Relics that a player is given beside his Town Center. They are nobody's until a Monk takes one."""
    for number, player in enumerate(battle.players, start=YOU):
        count = int(sum(each.value or 0 for each in player.effects if each.do == "relics_at_home"))
        start = field.start(number) if count else None
        if start is None:
            continue
        used = closed_to(field, start)
        for _ in range(count):
            place = closest_free(used, field.size, start, Kind.VILLAGER, _RELICS_AWAY)
            used |= set(place.tiles())
            _ = scenario.unit_manager.add_unit(PlayerId.GAIA, unit_const=OtherInfo.RELIC.ID, x=place.x, y=place.y)
