"""Pit: what the middle holds."""

import math

import pytest
from feature_maps import of

from crucible.field import Kind
from crucible.maps import make
from crucible.maps.canvas import NoPlaceError
from crucible.maps.walk import beside, reachable

CENTRES = {"gold": Kind.GOLD, "stone": Kind.STONE, "wood": Kind.TREE, "animals": Kind.DEER, "mountain": Kind.CLIFF}


@pytest.mark.parametrize("centre", list(CENTRES))
@pytest.mark.parametrize("players", [2, 5, 8])
def test_a_pit_holds_what_its_dial_says(centre: str, players: int) -> None:
    field = of("pit", players, centre=centre)
    middle = field.size / 2
    there = sum(
        t.kind is CENTRES[centre] and math.dist((t.x, t.y), (middle, middle)) < 0.2 * field.size for t in field.things
    )
    assert there >= 5
    assert not any(math.dist(tile, (middle, middle)) < 0.2 * field.size for tile in field.water())


@pytest.mark.parametrize("players", [2, 5, 8])
def test_one_gets_into_a_wooded_pit(players: int) -> None:
    field = of("pit", players, centre="wood")
    around = [tile for t in field.start(1).tiles() for tile in beside(t)]
    middle = field.size / 2
    here = reachable(field.size, field.blocked(), around)
    assert sum(math.dist(tile, (middle, middle)) < 0.08 * field.size for tile in here) > 10


@pytest.mark.parametrize("centre", ["gold", "stone", "wood", "animals"])
def test_no_loose_cliff_crowds_the_rim_of_a_pit(centre: str) -> None:
    field = of("pit", 4, centre=centre)
    middle = (field.size / 2, field.size / 2)
    cliffs = [math.dist((t.x, t.y), middle) for t in field.things if t.kind is Kind.CLIFF]
    assert all(each > 0.15 * field.size + 8 for each in cliffs)


@pytest.mark.parametrize("centre", list(CENTRES))
def test_a_walled_duel_has_room_for_every_middle(centre: str) -> None:
    assert of("pit", 2, seed=110, centre=centre, start="stone")


@pytest.mark.parametrize("players", [6, 8])
def test_a_wooded_pit_is_as_far_from_one_as_from_another(players: int) -> None:
    spec = [make.Spec(seed, "pit", tuple(range(players)), {"centre": "wood"}) for seed in range(12)]
    refused = 0
    for each in spec:
        try:
            _, wrong = make._tried(each, 0)  # pyright: ignore[reportPrivateUsage] the first try, without the ones after
        except NoPlaceError:
            refused += 1
        else:
            refused += bool(wrong)
    assert refused <= 2
