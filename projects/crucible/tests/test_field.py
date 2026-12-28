"""The one battle that goes into the game today, on its map."""

import math

from crucible.battle import Battle
from crucible.field import ENEMY, YOU, Kind


def test_the_battle_plays_on_a_map_for_you_and_one_enemy() -> None:
    field = Battle(seed=1, mark=1).field()
    assert field.players() == (YOU, ENEMY)
    assert field == Battle(seed=1, mark=2).field()


def test_a_short_battle_puts_the_enemy_close_to_you() -> None:
    field = Battle(seed=1, mark=1, short=True).field()
    enemy = [t for t in field.things if t.player == ENEMY]
    assert [t.kind for t in enemy] == [Kind.BARRACKS, Kind.VILLAGER]
    assert all(8 <= math.dist((t.x, t.y), (field.start(YOU).x, field.start(YOU).y)) <= 16 for t in enemy)
    assert sum(t.kind is Kind.MILITIA for t in field.things) == 10
    assert field.ground == Battle(seed=1, mark=1).field().ground
