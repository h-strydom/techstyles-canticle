"""Modifiers reach exactly those they are meant for, and none is rolled that cannot be given."""

import re
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from melee_battles import battle

from crucible.battle import Battle
from crucible.civs.load import load
from crucible.field import Kind as Thing
from crucible.give.able import why_not
from crucible.melee import pool
from crucible.melee.battle_of import CannotPlayError, battle_of
from crucible.melee.model import Chosen, Enemy, Kind, Side
from crucible.scenario_file import write
from scenarios.library import opened

SHIPPED = pool.load()


def of(name: str, level: int = 1) -> Chosen:
    return Chosen(name, name, level, 10 * level)


def script(found: Battle, folder: Path) -> str:
    path = folder / "battle.aoe2scenario"
    write(found, path)
    return "\n".join(e.message for e in opened(path).trigger_manager.triggers[0].effects)


def changes(text: str) -> dict[int, list[tuple[str, ...]]]:
    """Give what the script changes for each player."""
    found: dict[int, list[tuple[str, ...]]] = {}
    pattern = r"xsEffectAmount\((\w+), (\d+), (\w+), ([\d.-]+), (\d)\);"
    for *what, player in cast("list[tuple[str, str, str, str, str]]", re.findall(pattern, text)):
        found.setdefault(int(player), []).append(tuple(what))
    return found


def creations(text: str) -> list[tuple[int, float, float]]:
    pattern = r"xsCreateUnit\(\d+, (\d), xsVectorSet\(([\d.]+), ([\d.]+),"
    found = cast("list[tuple[str, str, str]]", re.findall(pattern, text))
    return [(int(player), float(x), float(y)) for player, x, y in found]


def test_nothing_in_the_shipped_pool_is_more_than_the_game_can_be_given() -> None:
    catalogue = load()
    assert {each.id: why_not(catalogue, each.effects) for each in SHIPPED.modifiers} == {
        each.id: "" for each in SHIPPED.modifiers
    }
    assert {each.kind for each in SHIPPED.modifiers} == set(Kind)


def test_a_modifier_that_cannot_be_given_is_never_offered(tmp_path: Path) -> None:
    text = (
        '{"test": false, "enemies": [], "modifiers": [{"id": "x", "name": "X", "kind": "boon", "points": 1,'
        ' "effects": [{"do": "times", "stat": "train_time", "on": ["class:Infantry"], "value": 0.5}],'
        ' "proof": {"results": "seen.md", "match": "match 1", "effects": "?"}}]}'
    )
    _ = (tmp_path / "pool.json").write_text(text, encoding="utf-8")
    found = pool.load(tmp_path / "pool.json")
    assert why_not(load(), found.modifiers[0].effects)
    assert not pool.offered(found, tmp_path).modifiers


def test_a_battle_with_a_modifier_that_is_not_known_is_refused() -> None:
    with pytest.raises(CannotPlayError):
        _ = battle_of(replace(battle(), boons=(of("gone"),)), SHIPPED, 1)


def test_a_global_is_for_all_a_boon_for_you_and_a_curse_for_its_enemy(tmp_path: Path) -> None:
    rolled = replace(
        battle(enemies=2, side=Side.APART),
        enemies=(Enemy("Franks", (of("hardy_people"),)), Enemy("Goths")),
        globals=(of("cheap_siege"),),
        boons=(of("deep_pockets"),),
    )
    found = changes(script(battle_of(rolled, SHIPPED, 1), tmp_path))
    everyone = set(found[3])
    assert everyone
    assert everyone < set(found[1])
    assert everyone < set(found[2])
    yours, theirs = set(found[1]) - everyone, set(found[2]) - everyone
    assert yours == {("cModResource", "3", "cAttributeAdd", "200.000000")}
    assert {what for _, _, what, _ in theirs} == {"0"}  # hit points


def test_an_ally_gets_the_global_and_not_your_boon(tmp_path: Path) -> None:
    rolled = replace(
        battle(side=Side.ALLY),
        ally="Teutons",
        enemies=(Enemy("Franks"), Enemy("Goths")),
        globals=(of("full_stores"),),
        boons=(of("deep_pockets"),),
    )
    found = changes(script(battle_of(rolled, SHIPPED, 1), tmp_path))
    assert set(found[2]) < set(found[1])
    assert ("cModResource", "3", "cAttributeAdd", "200.000000") not in found[2]


def test_each_level_is_given_once_more(tmp_path: Path) -> None:
    twice = replace(battle(), enemies=(Enemy("Franks", (of("fast_hands", 2),)),))
    once = replace(battle(), enemies=(Enemy("Franks", (of("fast_hands"),)),))
    found = changes(script(battle_of(twice, SHIPPED, 1), tmp_path))[2]
    assert len(found) == 2 * len(changes(script(battle_of(once, SHIPPED, 1), tmp_path))[2])


@pytest.mark.parametrize("dials", [(), (("start", "stone"),)], ids=["open", "walls"])
def test_units_that_are_given_stand_on_free_ground_by_their_player(
    tmp_path: Path, dials: tuple[tuple[str, str], ...]
) -> None:
    rolled = replace(battle(), enemies=(Enemy("Franks"),), boons=(of("head_start"),))
    found = replace(battle_of(rolled, SHIPPED, 1), kind="arabia", dials=dials)
    field = found.field()
    used = field.blocked() | {tile for t in field.things for tile in t.tiles()}
    made = creations(script(found, tmp_path))
    town = next(t for t in field.things if t.player == 1 and t.kind is Thing.TOWN_CENTER)
    assert [player for player, _, _ in made] == [1, 1, 1]
    assert all((int(x), int(y)) not in used and abs(x - town.x) + abs(y - town.y) < 16 for _, x, y in made)
