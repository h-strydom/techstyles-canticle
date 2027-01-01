from dataclasses import replace

import pytest
from run_rules import only

from crucible.battle import RESOURCES
from crucible.field import Kind
from crucible.maps.make import Spec, make
from crucible.melee.battle_of import CannotPlayError, battle_of
from crucible.melee.curses import chosen
from crucible.melee.model import Chosen, Rolled
from crucible.run.deal import deal
from crucible.scenario_players import set_up
from scenarios.library import blank

_HORDE = only("horde")
# No theme takes the trees today, so the Horde does here.
ABLE = replace(_HORDE, themes=tuple(replace(each, holds=(*each.holds, "no_trees")) for each in _HORDE.themes))


def rule(name: str) -> Chosen:
    return chosen(next(m for m in ABLE.pool.modifiers if m.id == name))


def dealt(limit: int) -> list[Rolled]:
    found: list[Rolled] = []
    for seed in range(200):
        found += [b for b in deal(ABLE, seed)[1] if any(g.id == "no_trees" for g in b.globals)]
        if len(found) >= limit:
            break
    assert len(found) >= limit
    return found[:limit]


@pytest.mark.parametrize(
    ("kind", "dials"),
    [("arabia", {}), ("arabia", {"start": "stone"}), ("golden-pit", {"start": "palisade", "middle": "hunt"})],
)
@pytest.mark.parametrize("players", [2, 4])
def test_a_map_without_woods_has_no_tree_and_passes_its_checks(kind: str, dials: dict[str, str], players: int) -> None:
    for seed in range(4):
        field = make(Spec(seed, kind, tuple(range(players)), dials, woods=False))
        assert not [t for t in field.things if t.kind is Kind.TREE]


@pytest.mark.parametrize(("kind", "dials"), [("black-forest", {}), ("golden-pit", {"middle": "wood"})])
def test_a_map_that_is_about_wood_keeps_it(kind: str, dials: dict[str, str]) -> None:
    with pytest.raises(ValueError, match="trees"):
        _ = make(Spec(1, kind, (1, 2), dials, woods=False))


def test_a_dealt_battle_without_trees_has_none_and_more_wood_for_everybody() -> None:
    for found in dealt(12):
        battle = battle_of(found, ABLE.pool, 1)
        field = battle.field()
        assert not [t for t in field.things if t.kind is Kind.TREE]
        scenario = blank()
        set_up(scenario, battle, field)
        players = scenario.player_manager.players[1 : len(battle.players) + 1]
        assert all(player.wood > RESOURCES["wood"] for player in players)


def test_trees_and_markets_are_never_both_taken() -> None:
    found = dealt(1)[0]
    both = replace(found, globals=(*found.globals, rule("no_market")))
    with pytest.raises(CannotPlayError):
        _ = battle_of(both, ABLE.pool, 1)
