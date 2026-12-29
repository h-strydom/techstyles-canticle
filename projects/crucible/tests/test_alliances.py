"""The scenario that is built is read back: each pair of players stands as the card says, on every map."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import LIVE, battle

from crucible.battle import Battle
from crucible.field import Field, Kind, Thing
from crucible.maps.archetypes import ARCHETYPES
from crucible.melee import field_map
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Enemy, Rolled, Side
from crucible.scenario_file import write
from scenarios.library import Scenario, opened

ALLY, ENEMY = 0, 3  # as a scenario holds them
CIVS = ("Franks", "Goths", "Teutons", "Japanese", "Chinese", "Persians", "Turks", "Vikings")
# Each way to take sides, with the fewest players it can have.
SIDES = {Side.ALONE: 2, Side.APART: 3, Side.ALLY: 4}
EVERY = [(kind, side, n) for kind in ARCHETYPES for side, least in SIDES.items() for n in range(least, 9)]


def card(side: Side, players: int) -> Rolled:
    enemies = players - (2 if side is Side.ALLY else 1)
    return replace(
        battle(side=side),
        enemies=tuple(Enemy(civ) for civ in CIVS[:enemies]),
        ally=CIVS[-1] if side is Side.ALLY else "",
    )


def empty_land(monkeypatch: pytest.MonkeyPatch) -> None:
    """Give every player a Town Center on a small empty field. Who stands how does not depend on the map, and a whole
    one takes the library many seconds to write and read.
    """

    def field(self: Battle) -> Field:
        towns = (Thing(Kind.TOWN_CENTER, 4.0 * n, 20.0, n) for n in range(1, len(self.players) + 1))
        return Field(40, tuple(towns), teams=self.teams)

    monkeypatch.setattr(Battle, "field", field)


def together(side: Side, one: int, other: int) -> bool:
    """Say what the card says of two players: you are 1, then your ally if you have one, then the enemies."""
    yours = {1, 2} if side is Side.ALLY else {1}
    if one in yours or other in yours:
        return one in yours and other in yours
    return side is not Side.APART


@pytest.mark.parametrize(("kind", "side", "players"), EVERY)
def test_each_pair_of_players_stands_as_the_card_says(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str, side: Side, players: int
) -> None:
    if (side, players) != (Side.ALLY, 8):  # one whole scenario of each kind of map, as the game gets it
        empty_land(monkeypatch)
    given = replace(battle_of(card(side, players), LIVE, 5), kind=kind, dials=())
    path = tmp_path / "battle.aoe2scenario"
    write(given, path)

    scenario = opened(path)
    manager = scenario.player_manager
    assert manager.active_players == players
    for one in range(1, players + 1):
        player = manager.players[one]
        for other in (n for n in range(1, players + 1) if n != one):
            expected = ALLY if together(side, one, other) else ENEMY
            assert (player.diplomacy or [])[other - 1] == expected, f"{one} towards {other}"
        has_allies = any(together(side, one, n) for n in range(1, players + 1) if n != one)
        assert bool(player.allied_victory) is has_allies, f"allied victory of {one}"
        assert shares_sight(scenario, one) is has_allies, f"shared sight of {one}"
    assert scenario.option_manager.lock_teams


def shares_sight(scenario: Scenario, player: int) -> bool:
    scripts = scenario.trigger_manager.triggers[0].effects
    return any(f"xsEffectAmount(cModResource, 50, cAttributeSet, 1.000000, {player});" in e.message for e in scripts)


def test_the_cards_teams_are_those_of_the_map() -> None:
    found = card(Side.ALLY, 6)
    given = battle_of(found, LIVE, 5)
    assert given.teams == field_map.spec(found).teams
    assert [each.civ for each in given.players] == ["Britons", found.ally, *(e.civ for e in found.enemies)]
