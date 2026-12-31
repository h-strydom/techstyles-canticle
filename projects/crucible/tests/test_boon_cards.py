"""What the player reads of a boon, a curse and a run before he acts on it."""

import re
from dataclasses import replace
from itertools import pairwise
from pathlib import Path

from run_rules import RULES, due, only
from seen_reports import POOL

from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.melee import field_map
from crucible.melee.model import Chosen, Kind, Rolled
from crucible.melee.prices import load as prices
from crucible.run import crown, progress
from crucible.run.picks import boons, cards
from crucible.run.titles import titles
from crucible.run.wild import rule_boons
from crucible.screen.board import Cards
from crucible.screen.melee import Melee
from crucible.screen.modifier_words import said
from crucible.screen.run import RunTable
from crucible.session import Session

_ART = Path(__file__).parents[3] / "borrowed" / "game-art"
_TO_YOU = re.compile(r"\byou(r)?\b", re.IGNORECASE)


def test_no_curse_and_no_rule_for_everyone_speaks_to_the_player() -> None:
    words = Cards(POOL, prices())
    for each in POOL.modifiers:
        if each.kind is not Kind.BOON:
            for level in (1, 2, 3):
                text = words.text(Chosen(each.id, each.name, level, 0))
                assert not _TO_YOU.search(text), f"{each.id}: {text}"


def test_what_the_enemies_start_with_says_the_number_first_and_whose_it_is() -> None:
    words = Cards(POOL, prices())
    assert words.text(Chosen("stone_stores", "Stone stores", 2, 0)) == "+600 starting stone: Enemies"


def test_every_boon_has_a_name_of_its_own_and_a_picture_of_the_game() -> None:
    named = titles()
    every = [*(each.id for each in POOL.modifiers if each.kind is Kind.BOON), *(each.id for each in rule_boons())]
    assert not set(every) - set(named)
    assert len({named[each].title for each in every}) == len(every)
    for each in every:
        assert (_ART / f"{named[each].art}.webp").is_file(), each


def test_no_price_is_said_with_a_nought() -> None:
    costs = [each.costs for each in POOL.modifiers if each.wild]
    assert not [each for each in costs if each.startswith("0 ") or " 0 " in each]
    assert "No Elite upgrade: your unique unit" in costs


def test_no_pick_holds_two_wild_boons() -> None:
    wild = {each.id for each in boons(RULES) if each.wild}
    for seed in range(1, 300):
        save = progress.open_run(due(), RULES, seed)
        assert save.run
        for stage in (1, 2, 3, 4):
            offered = cards(RULES, replace(save.run, stage=stage))
            assert sum(each.id in wild for each in offered) <= 1, (seed, stage)


def _maps(battles: tuple[Rolled, ...]) -> list[str]:
    return [field_map.spec(each).archetype for each in battles]


def test_a_map_comes_at_most_twice_in_a_run_and_not_twice_in_a_row() -> None:
    for name in ("walls_of_stone", "horde"):
        for seed in range(1, 200):
            run = progress.open_run(due(), only(name), seed).run
            assert run
            maps = _maps(run.battles)
            assert max(map(maps.count, maps)) <= 2, (name, seed, maps)
            assert not any(a == b for a, b in pairwise(maps)), (name, seed, maps)


def test_a_swapped_map_keeps_to_the_same_rule() -> None:
    for seed in range(1, 100):
        save = progress.open_run(due(), RULES, seed)
        assert save.run
        save = replace(save, run=replace(save.run, upgrades={"swaps": 3}))
        for place in (0, 2, 4):
            assert save.run
            before = _maps(save.run.battles)
            try:
                save = crown.swap(save, RULES, place)
            except crown.UpgradeError:  # the two other maps are both in the run twice
                others = before[:place] + before[place + 1 :]
                assert sorted(map(others.count, set(others))) == [2, 2], (seed, before)
                continue
            assert save.run
            maps = _maps(save.run.battles)
            assert maps[place] != before[place]
            assert max(map(maps.count, maps)) <= 2, (seed, maps)


def test_what_holds_on_every_map_of_a_theme_is_shown_with_it(tmp_path: Path) -> None:
    rules = only("lean_years")
    melee = Melee(Session(None), rules.pool, rules.prices, tmp_path / "save.json", sample=True)
    melee.keep(due())
    page = RunTable(melee, rules, sample=True).page()
    assert page.theme
    assert [(each.name, each.everyone) for each in page.theme.always] == [("Few mines", True), ("Little food", True)]


def test_what_is_trained_is_trained_faster_and_what_is_built_takes_less_time() -> None:
    catalogue = load()
    units = Effect("faster", stat="train_time", on=("@barracks_units",), value=1.25)
    assert said(catalogue, (units,)) == "+25% training speed: Barracks units"
    buildings = Effect("faster", stat="train_time", on=("House", "Castle"), value=1.3)
    assert said(catalogue, (buildings,)) == "-23% build time: Houses and Castles"


def test_a_common_boon_is_named_in_the_pool_by_the_words_that_its_effects_give() -> None:
    catalogue = load()
    for each in POOL.modifiers:
        if each.kind is Kind.BOON and not each.wild:
            assert each.name == said(catalogue, each.effects), each.id


def test_every_curse_and_rule_for_everyone_leads_with_the_number_and_says_whose_it_is() -> None:
    words = Cards(POOL, prices())
    for each in POOL.modifiers:
        if each.kind is not Kind.BOON and each.id != "no_trees":
            text = words.text(Chosen(each.id, each.name, 1, 0))
            assert re.match(r"([+-]\d|No )", text), text
            assert text.endswith(": Enemies" if each.kind is Kind.CURSE else ": Everyone"), text


def test_a_boon_of_a_save_that_has_no_name_of_its_own_still_has_a_picture(tmp_path: Path) -> None:
    melee = Melee(Session(None), RULES.pool, RULES.prices, tmp_path / "save.json", sample=True)
    melee.keep(due())
    table = RunTable(melee, RULES, sample=True)
    _ = table.page()
    kept = melee.kept()
    assert kept.run
    old = (Chosen("a_boon_of_old", "Wood stacks", 1, 10), Chosen("deep_pockets", "+200 gold at the start", 1, 10))
    melee.keep(replace(kept, run=replace(kept.run, picks=old)))
    held = table.page().held
    assert [(each.name, each.gives) for each in held] == [
        ("Wood stacks", "Wood stacks"),
        ("Paymaster", "+200 starting gold"),
    ]
    assert all((_ART / f"{each.art}.webp").is_file() for each in held)


def test_walls_on_every_map_are_said_in_one_line(tmp_path: Path) -> None:
    rules = only("walls_of_stone")
    melee = Melee(Session(None), rules.pool, rules.prices, tmp_path / "save.json", sample=True)
    melee.keep(due())
    page = RunTable(melee, rules, sample=True).page()
    assert page.theme
    assert "Every town starts walled" in [each.name for each in page.theme.always]
    assert (_ART / f"{page.theme.art}.webp").is_file()
