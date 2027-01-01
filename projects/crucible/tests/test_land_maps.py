"""The maps with levels: what a level says is on the map, and a start stays playable at every one."""

import functools
import math

import pytest

from crucible.field import Field, Kind
from crucible.maps import make
from crucible.maps.archetypes import LAND
from crucible.maps.check import problems

LEVELS = ("low", "normal", "high")
# As the game's own Arabia has them.
RELICS = {2: 5, 4: 7, 8: 9}


@functools.cache
def _map(kind: str, players: int = 2, seed: int = 11, **dials: str) -> Field:
    teams = tuple(n * 2 // players for n in range(players))
    return make.make(make.Spec(seed, kind, teams, dials))


def _count(field: Field, kind: Kind) -> int:
    return sum(t.kind is kind for t in field.things)


@pytest.mark.parametrize("kind", list(LAND))
@pytest.mark.parametrize("players", range(2, 9))
def test_every_kind_has_a_map_for_every_number_of_players(kind: str, players: int) -> None:
    field = make.make(make.Spec(players, kind, tuple(range(players))))
    assert len(field.players()) == players


@pytest.mark.parametrize(
    ("dial", "kind"), [("wood", Kind.TREE), ("gold", Kind.GOLD), ("stone", Kind.STONE), ("food", Kind.SHEEP)]
)
def test_a_higher_level_has_more_of_it(dial: str, kind: Kind) -> None:
    counts = [_count(_map("arabia-2", **{dial: level}), kind) for level in LEVELS]
    assert counts == sorted(set(counts))


@pytest.mark.parametrize("kind", list(LAND))
def test_a_start_is_playable_with_everything_low(kind: str) -> None:
    dials = {d.name: "low" for d in LAND[kind].dials if "low" in d.choices}
    for players in (2, 8):
        field = _map(kind, players, **dials)
        for player in field.players():
            start = field.start(player)
            near = [t for t in field.things if math.dist((t.x, t.y), (start.x, start.y)) <= 30]
            assert sum(t.kind is Kind.SHEEP for t in near) >= 6
            assert sum(t.kind is Kind.TREE for t in near) >= 80
            assert sum(t.kind is Kind.GOLD for t in near) >= 4


@pytest.mark.parametrize(("players", "normal"), RELICS.items())
def test_relics_are_as_many_as_in_the_game_and_change_with_the_level(players: int, normal: int) -> None:
    low, found, high = (_count(_map("arabia-2", players, relics=level), Kind.RELIC) for level in LEVELS)
    assert found == normal
    assert low < found < high


@pytest.mark.parametrize("kind", list(LAND))
def test_a_map_with_levels_follows_from_its_spec(kind: str) -> None:
    assert make.make(make.Spec(5, kind)) == make.make(make.Spec(5, kind))
    assert make.make(make.Spec(5, kind)) != make.make(make.Spec(6, kind))


def test_a_map_with_levels_passes_the_check_of_every_map() -> None:
    assert problems(_map("arabia-2", gold="high")) == []


def test_a_map_of_the_new_kinds_has_no_old_dial() -> None:
    with pytest.raises(ValueError, match="no dial"):
        _ = make.make(make.Spec(1, "arabia-2", dials={"mines": "rich"}))


@pytest.mark.parametrize("players", [2, 8])
def test_normal_arabia_has_what_the_arabia_of_the_game_has_for_each_player(players: int) -> None:
    field = _map("arabia-2", players)
    for kind, each in ((Kind.SHEEP, 8), (Kind.BOAR, 2), (Kind.DEER, 6), (Kind.BERRIES, 6), (Kind.GOLD, 18)):
        assert _count(field, kind) == each * players, kind
    assert _count(field, Kind.STONE) == 12 * players
    assert _count(field, Kind.WOLF) > 0
