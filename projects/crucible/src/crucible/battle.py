"""One battle as the game gets it: who plays, with what, on which map, and what wins it."""

import secrets
from dataclasses import dataclass, replace

from crucible.civs.model import Effect
from crucible.field import ENEMY, NOBODY, YOU, Field, Kind, Thing
from crucible.give.model import Command
from crucible.goals import CONQUER, KING
from crucible.maps.make import Spec, make
from crucible.places import closed_to, closest_free, taken

RESOURCES = {"food": 200, "wood": 200, "gold": 100, "stone": 200}
# Without trees this is all the wood there is until the Market: a Mill, a second building, the Feudal Age, the Market
# and something left. A guess that a match has to show.
WOOD_WITHOUT_TREES = 1000
POPULATION = 100  # the owner's: without upgrades; all that raises it ends at the cap (give/data/caps.json)
SOLDIERS_OF_A_SHORT_BATTLE = 10
ENEMY_AWAY = 8  # tiles from your Town Center to the enemy in a short battle
SOLDIERS_AWAY = 3  # tiles from your Town Center to your soldiers in a short battle
KING_AWAY = 5  # tiles from a Town Center to its King
BUILDINGS_AWAY = 6  # tiles from your Town Center to what stands near it from the start
WILD_AWAY = 12  # tiles from your Town Center to an animal of nobody


def new_mark() -> int:
    """Draw the number that tells the report of one load into the game from that of any other."""
    return secrets.randbelow(10**9 - 1) + 1


@dataclass(frozen=True)
class Player:
    """One player. `civ` is its name on the card, and `effects` what only the script gives it, each level once."""

    civ: str
    team: int
    effects: tuple[Effect, ...] = ()
    commands: tuple[Command, ...] = ()  # of a mixed civilization, ahead of the effects


DUEL = (Player("Britons", 1), Player("Franks", 2))


@dataclass(frozen=True)
class Battle:
    """One battle. `mark` tells its report from that of any other.

    Player 1 is you, and player n is `players[n - 1]`. A short battle is for trying the way there and back: the enemy
    does nothing, and owns a Barracks and a Villager close to you. A player with only Houses is defeated at once
    (F-0016), so the Barracks has to be there.
    """

    seed: int
    mark: int
    short: bool = False
    pieces: tuple[tuple[str, str], ...] = ()  # Yours, each as its key and version.
    players: tuple[Player, ...] = DUEL
    kind: str = "arabia"
    dials: tuple[tuple[str, str], ...] = ()
    goal: str = CONQUER.id
    woods: bool = True
    stands: tuple[tuple[Kind, int], ...] = ()  # more on the map than it was drawn with, each with its player

    @property
    def teams(self) -> tuple[int, ...]:
        """Return the team of each player."""
        return tuple(each.team for each in self.players)

    def resources(self) -> dict[str, int]:
        """Return what every player starts with."""
        return RESOURCES if self.woods else {**RESOURCES, "wood": WOOD_WITHOUT_TREES}

    def enemies(self) -> tuple[int, ...]:
        """Return the numbers of the players who are not on your side."""
        return tuple(n for n, each in enumerate(self.players, start=YOU) if each.team != self.players[0].team)

    def field(self) -> Field:
        """Return the map as it is played."""
        field = make(Spec(self.seed, self.kind, self.teams, dict(self.dials), woods=self.woods))
        if self.short:
            field = _shortened(field)
        field = _with_stands(field, self.stands)
        return _with_kings(field, self.enemies()) if self.goal == KING.id else field


def _shortened(field: Field) -> Field:
    """Leave the enemy only a Barracks and a Villager, both beside you, and give you soldiers."""
    start = field.start(YOU)
    things = [thing for thing in field.things if thing.player != ENEMY]
    used = taken(replace(field, things=tuple(things)))
    for kind, player, away, count in (
        (Kind.BARRACKS, ENEMY, ENEMY_AWAY, 1),
        (Kind.VILLAGER, ENEMY, ENEMY_AWAY, 1),
        (Kind.MILITIA, YOU, SOLDIERS_AWAY, SOLDIERS_OF_A_SHORT_BATTLE),
    ):
        for _ in range(count):
            found = closest_free(used, field.size, start, kind, away)
            things.append(replace(found, player=player))
            used |= set(found.tiles())
    return replace(field, things=tuple(things))


def _with_stands(field: Field, stands: tuple[tuple[Kind, int], ...]) -> Field:
    """Put more on the map, on free tiles near your Town Center."""
    start = field.start(YOU)
    for kind, player in stands:
        away = WILD_AWAY if player == NOBODY else BUILDINGS_AWAY
        found = closest_free(closed_to(field, start), field.size, start, kind, away)
        field = replace(field, things=(*field.things, replace(found, player=player)))
    return field


def _with_kings(field: Field, players: tuple[int, ...]) -> Field:
    kings: list[Thing] = []
    for player in players:
        start = field.start(player)
        found = closest_free(closed_to(field, start), field.size, start, Kind.KING, KING_AWAY)
        kings.append(replace(found, player=player))
    return replace(field, things=(*field.things, *kings))
