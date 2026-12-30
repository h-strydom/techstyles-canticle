"""Writes a match of the bench: flat grass, passive players who each own the buildings that make units."""

from pathlib import Path

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.object_support import Civilization  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.bench import castle, castle_script, reading
from crucible.bench.castle import CastlePlan
from crucible.bench.group import CONTROL
from crucible.bench.plan import Plan
from crucible.civs.load import Catalogue
from crucible.give.scenario import add as add_pieces
from crucible.give.versions import of_versions
from scenarios.library import Scenario, blank, saved
from scenarios.rome import Seat, Spot, place, set_up

SIZE = 200
STOCK = 500  # So that a gift of less than nothing shows.
_ZONE = 64  # Each player has a square of this width, three in a row.
_BUILDINGS = (
    (BuildingInfo.TOWN_CENTER.ID, 8, 8),
    (BuildingInfo.CASTLE.ID, 18, 8),
    (BuildingInfo.STABLE.ID, 28, 8),
    (BuildingInfo.BARRACKS.ID, 38, 8),
    (BuildingInfo.ARCHERY_RANGE.ID, 48, 8),
    (BuildingInfo.SIEGE_WORKSHOP.ID, 58, 8),
    (BuildingInfo.MONASTERY.ID, 58, 20),
)
_GIFTS, _HURT = 16, 30  # tiles from the top of a zone


def _zone(player: int) -> tuple[int, int]:
    row, column = divmod(player - 1, 3)
    return 4 + column * _ZONE, 4 + row * _ZONE


def _field(players: int, civilizations: dict[int, str], default: str, *, friendly: bool) -> Scenario:
    """Give flat grass on which each player has his square with the buildings that make units."""
    seats = [
        Seat(f"Player {n}", "", human=n == 1, without_ai=n != 1, food=STOCK, wood=STOCK, gold=STOCK, stone=STOCK)
        for n in range(1, players + 1)
    ]
    scenario = blank()
    friends = [(a, b) for a in range(1, players + 1) for b in range(a + 1, players + 1)] if friendly else []
    set_up(scenario, SIZE, seats, friends)
    for number in range(1, players + 1):
        player = scenario.player_manager.players[PlayerId(number)]
        civilization = Civilization[civilizations.get(number, default)]
        player.civilization = civilization
        player.architecture_set = civilization
        left, top = _zone(number)
        player.initial_player_view_x, player.initial_player_view_y = left + 8, top + 8
        for building, x, y in _BUILDINGS:
            _ = place(scenario, number, building, Spot(left + x, top + y))
    scenario.xs_manager.initialise_xs_trigger(insert_index=0)
    return scenario


def write(catalogue: Catalogue, found: Plan, path: Path) -> None:
    """Save the scenario of a plan."""
    subjects = {each.player for each in found.subjects}
    players = sorted(subjects | {CONTROL} | {each.control for each in found.subjects})
    # A hurt unit of a watching match dies under the arrows of a neighbour, so there all are friends.
    scenario = _field(max(players), dict(found.civilizations), found.civilization, friendly=found.watched)
    gifts = {
        player: of_versions(
            catalogue, [(s.key, s.version) for s in found.subjects if s.player == player and not s.withheld]
        )
        for player in sorted(subjects)
    }
    starts = {n: (_zone(n)[0] + 2, _zone(n)[1] + _GIFTS) for n in players}
    add_pieces(scenario, gifts, starts, reading.GIVE_AT)
    hurt_at = {n: (_zone(n)[0] + 2, _zone(n)[1] + _HURT) for n in players}
    scenario.xs_manager.add_script(xs_string=reading.script(found, tuple(players), hurt_at))
    saved(scenario, path)


def write_castle(catalogue: Catalogue, found: CastlePlan, path: Path) -> None:
    """Save the scenario of a castle match. Every player has a second Castle, for a second unit."""
    civilizations = {each.player: each.civilization for each in found.holders}
    scenario = _field(max(civilizations), civilizations, "BRITONS", friendly=True)
    for number in civilizations:
        left, top = _zone(number)
        _ = place(scenario, number, BuildingInfo.CASTLE.ID, Spot(left + 28, top + 20))
    gifts = {
        each.player: of_versions(
            catalogue,
            [(s.key, s.version) for s in found.subjects if s.player == each.player],
            castle.way_of(each.role),
        )
        for each in found.holders
    }
    add_pieces(scenario, gifts, {n: _zone(n) for n in gifts}, reading.GIVE_AT)
    scenario.xs_manager.add_script(xs_string=castle_script.script(found))
    saved(scenario, path)
