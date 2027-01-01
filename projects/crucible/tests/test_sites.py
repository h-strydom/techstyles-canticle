"""A monument and ruins: fair to reach, taken by soldiers alone, and their bonus gone when they are lost."""

import re
from collections.abc import Iterable

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from feature_maps import of

from crucible import scenario_file
from crucible.field import BLOCKS, DECORATION, GATES, Field, Kind, Thing
from crucible.maps import make
from crucible.maps.walk import beside, distances
from crucible.sites import place, triggers
from crucible.sites import script as script_of_sites
from crucible.sites.data import BY_ID, SITES, Site
from crucible.sites.script import script
from scenarios.library import Scenario, Trigger, blank

ASKED = ("monument-gold", "villagers")


def _sites(field: Field) -> list[Thing]:
    return [t for t in field.things if t.kind is Kind.SITE]


def _walks(field: Field, site: Thing) -> list[float]:
    """Return the way of the nearest player of each side to a site."""
    blocked = {tile for t in field.things if t.kind in BLOCKS and t.kind not in GATES for tile in t.tiles()}
    around = {way for tile in site.tiles() for way in beside(tile)} - blocked
    found: dict[int, float] = {}
    for player, team in zip(field.players(), field.teams, strict=True):
        start = [way for tile in field.start(player).tiles() for way in beside(tile)]
        reach = distances(field.size, blocked, start, 1000)
        way = min(reach[tile] for tile in around if tile in reach)
        found[team] = min(way, found.get(team, way))
    return list(found.values())


@pytest.mark.parametrize("kind", ["arabia", "arabia-2", "divide", "pit", "black-forest-2"])
@pytest.mark.parametrize("players", [2, 5, 8])
def test_every_site_is_as_far_for_one_side_as_for_another_and_stands_on_nothing(kind: str, players: int) -> None:
    teams = tuple(n * 2 // players for n in range(players))
    plain = make.make(make.Spec(3, kind, teams))
    field = place.on(plain, [BY_ID[name] for name in ASKED])
    solid = [t for t in plain.things if t.kind not in DECORATION]
    assert [t for t in field.things if t.kind not in {*DECORATION, Kind.SITE}] == solid
    found = _sites(field)
    assert [t.frame for t in found] == [BY_ID[name] for name in ASKED]
    others = {tile for t in field.things if t.kind is not Kind.SITE for tile in t.tiles()}
    for site in found:
        assert not others & set(site.tiles())
        walks = _walks(field, site)
        assert max(walks) - min(walks) <= 12
        assert min(walks) >= 20


@pytest.mark.parametrize("site", SITES, ids=[each.id for each in SITES])
def test_a_bonus_is_taken_back_exactly_and_says_its_number_first(site: Site) -> None:
    assert re.match(r"[+-]\d", site.words)
    for gift in site.gifts:
        if gift.effect == "cMulAttribute":
            assert gift.give * gift.take == pytest.approx(1)
        else:
            assert gift.give + gift.take == 0


def _written(teams: tuple[int, ...]) -> tuple[Scenario, Field]:
    field = place.on(of("arabia-2", len(teams)), [BY_ID["villagers"]])
    field = Field(field.size, field.things, field.ground, field.heights, teams)
    scenario = blank()
    scenario.map_manager.map_size = field.size
    _ = scenario_file.objects(scenario, field)
    triggers.add(scenario, field, [f"player {n}" for n in field.players()])
    return scenario, field


def _holds(trigger: Trigger, there: set[int], values: dict[int, int]) -> bool:
    """Say whether a trigger's conditions on soldiers and variables are met."""
    holds = True
    for condition in trigger.conditions:
        if condition.variable >= 0:
            met = values.get(condition.variable, 0) == condition.quantity
        else:
            assert condition.object_type > 0
            met = condition.source_player in there
        holds &= met != (condition.inverted == 1)
    return holds


def _takers(scenario: Scenario, soldiers: Iterable[int], values: dict[int, int]) -> set[float]:
    """Say who would take the site with these players' soldiers there, by the conditions of the written triggers."""
    there, found = set(soldiers), set[float]()
    for trigger in scenario.trigger_manager.triggers:
        takes = [e for e in trigger.effects if e.variable == triggers.FIRST_VARIABLE and e.quantity]
        if takes and _holds(trigger, there, values):
            found.add(takes[0].quantity)
    return found


@pytest.mark.parametrize(
    ("soldiers", "holder", "takes"),
    [
        ((1,), 0, {1}),
        ((3,), 1, {3}),
        ((1, 3), 0, set[int]()),  # an enemy stands there too
        ((2,), 1, set[int]()),  # an ally holds it
        ((1,), 1, set[int]()),  # it is his already
        ((), 1, set[int]()),  # it stays his when he leaves
        ((1, 2), 0, {1, 2}),
    ],
)
def test_who_takes_a_site(soldiers: tuple[int, ...], holder: int, takes: set[int]) -> None:
    scenario, _ = _written((0, 0, 1, 1))
    assert _takers(scenario, soldiers, {triggers.FIRST_VARIABLE: holder}) == takes


@pytest.mark.parametrize("out", ["defeated", "gone"])
def test_the_men_of_one_who_is_out_take_nothing(out: str) -> None:
    scenario, _ = _written((0, 1))
    variable = {"defeated": 0, "gone": script_of_sites.FIRST_GONE}[out]
    assert _takers(scenario, (1,), {variable: 1}) == set[float]()


def test_what_one_who_left_has_standing_at_a_site_is_cleared_away() -> None:
    scenario, _ = _written((0, 1))
    there = {2}
    cleared = {
        e.source_player
        for t in scenario.trigger_manager.triggers
        for e in t.effects
        if e.effect_type == EffectId.REMOVE_OBJECT and _holds(t, there, {script_of_sites.FIRST_GONE + 1: 1})
    }
    assert cleared == {2}


@pytest.mark.parametrize("way", ["falling", "leaving"])
def test_one_who_is_out_loses_his_site(way: str) -> None:
    scenario, _ = _written((0, 1))
    values = {triggers.FIRST_VARIABLE: 1, script_of_sites.FIRST_GONE: int(way == "leaving")}
    met = [
        t
        for t in scenario.trigger_manager.triggers
        if any(e.variable == triggers.FIRST_VARIABLE and e.quantity == 0 for e in t.effects)
        and all(values.get(c.variable, 0) == c.quantity for c in t.conditions if c.variable >= 0)
        # A condition on a player and not on a variable asks whether he is defeated.
        and [c.source_player for c in t.conditions if c.variable < 0] == ([1] if way == "falling" else [])
    ]
    assert met


def test_holding_a_site_keeps_nobody_alive_and_dies_with_nobody() -> None:
    scenario, field = _written((0, 1))
    effects = [e for t in scenario.trigger_manager.triggers for e in t.effects]
    assert not [e for e in effects if e.effect_type == EffectId.CHANGE_OWNERSHIP]
    site = next(t for t in field.things if t.kind is Kind.SITE)
    theirs = [u for p in field.players() for u in scenario.unit_manager.units[p]]
    assert not [u for u in theirs if abs(u.x - site.x) <= 2 and abs(u.y - site.y) <= 2]


def test_the_line_about_a_site_stands_in_the_middle_of_the_screen() -> None:
    scenario, _ = _written((0, 1))
    said = [
        e
        for t in scenario.trigger_manager.triggers
        for e in t.effects
        if e.effect_type == EffectId.DISPLAY_INSTRUCTIONS
    ]
    assert said
    assert {e.instruction_panel_position for e in said} == {1}


def test_nothing_of_a_site_is_said_in_the_chat() -> None:
    scenario, _ = _written((0, 1))
    effects = [e for t in scenario.trigger_manager.triggers for e in t.effects]
    assert any("Villagers" in (e.message or "") for e in effects)
    assert not [e for e in effects if e.effect_type == EffectId.SEND_CHAT]


def test_the_script_gives_and_takes_for_every_site() -> None:
    text = script([BY_ID["villagers"], BY_ID["stone"]], 2)
    assert "cFoodCost" in text
    assert "cAttributeStone" in text
