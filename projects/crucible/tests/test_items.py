"""Items: what a draw brings, what wearing and improving change, and how a worn one reaches the battle."""

import re
from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import LIVE, POOL_FILE, PRICES, battle

from crucible.civs.load import load as civs
from crucible.civs.load import load as load_civs
from crucible.civs.model import Effect
from crucible.civs.official import ATTRIBUTES, PLAYER_RESOURCES
from crucible.give import caps
from crucible.give.commands import commands
from crucible.give.model import Change
from crucible.melee import items, progress, save_file
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Item, Setup
from crucible.melee.pay import Reward
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.melee.yours import Yours
from crucible.screen import start
from crucible.screen.board import Cards
from crucible.screen.items_page import page
from crucible.screen.melee import Melee
from crucible.session import Session

CATALOGUE = items.load()
EVERY = items.all_of(CATALOGUE)
ALWAYS = replace(PRICES, draw={"glory": 0, "shards": 0, "item": 1}, win_sure={"shards": 0, "item": 1})


def drawn(owned: dict[str, str], offered: tuple[items.Item, ...], seed: int = 3) -> items.Drawn:
    return items.draw(CATALOGUE, offered, owned, seed=seed, difficulty="moderate", potential=0)


def won(save: Save, offered: tuple[items.Item, ...]) -> tuple[Save, list[Reward]]:
    save = progress.start(progress.roll_next(save, LIVE, ALWAYS, Setup(save.rolls + 1, "moderate")))
    return progress.settle(save, Result(save.mark, won=True), ALWAYS, offered)


def test_every_item_of_the_list_reads_at_every_rarity() -> None:
    for item in EVERY:
        for rarity in (items.UNIQUE,) if item.unique else items.RARITIES[:-1]:
            assert items.effects_at(item, rarity) or item.unique, item.id


def test_without_a_proof_no_item_is_offered(tmp_path: Path) -> None:
    assert items.offered(CATALOGUE, tmp_path) == ()


def test_what_the_script_cannot_give_is_not_offered() -> None:
    stave = items.by_name(CATALOGUE)["stave"]
    unwritten = replace(stave, main=replace(stave.main, effects=({"do": "unwritten", "by": "plus"},)))
    assert items.missing(unwritten)


def test_with_no_item_to_offer_a_draw_pays_the_shards_of_the_fallen() -> None:
    save, paid = won(Save(), ())
    assert not any(each.item for each in paid)
    assert all(each.kind == "shards" and each.civ and each.amount > 0 for each in paid)
    assert save.owned == {}


def test_a_drawn_item_is_owned_by_name_and_one_as_good_already_pays_shards() -> None:
    first = drawn({}, EVERY)
    assert first.item
    again = drawn({first.item: first.rarity}, EVERY)
    assert (again.item, again.shards > 0) == ("", True)


def test_potential_brings_the_rarer_ones_more_often() -> None:
    def rare(potential: int) -> int:
        found = (
            items.draw(CATALOGUE, EVERY, {}, seed=seed, difficulty="moderate", potential=potential)
            for seed in range(2000)
        )
        return sum(items.rank(each.rarity) >= items.rank("rare") for each in found)

    assert rare(10) > rare(0)


def test_one_item_is_worn_and_the_next_takes_its_place() -> None:
    assert CATALOGUE.rules.slots == 1
    assert items.wear(CATALOGUE, ("stave",), "boots") == ("boots",)


def table(folder: Path, save: Save) -> Melee:
    """Give a table with made-up data and every item, on a save like this one."""
    save_file.write(save, folder / "save.json")
    return Melee(Session(None), LIVE, PRICES, folder / "save.json", sample=True, items=EVERY)


def test_improving_takes_shards_of_any_civilisation_and_raises_the_rarity(tmp_path: Path) -> None:
    price = CATALOGUE.rules.improve["magic"]
    purse = {"shards:Franks": price - 1, "shards:Goths": 1, "glory": 5}
    melee = table(tmp_path, Save(owned={"stave": "normal"}, purse=purse))
    _ = melee.improve("stave", "normal")
    after = melee.kept()
    assert after.owned == {"stave": "magic"}
    assert after.purse == {"shards:Franks": 0, "shards:Goths": 0, "glory": 5}
    _ = melee.improve("stave", "magic")  # nothing is left
    assert melee.kept() == after


def test_the_page_has_a_tab_only_for_what_was_found() -> None:
    assert page(CATALOGUE, EVERY, Save()).tabs == ()
    found = page(CATALOGUE, EVERY, Save(owned={"boots": "magic"}, worn=("boots",)))
    assert [tab.id for tab in found.tabs] == ["army"]
    assert found.slots == ("boots",)
    assert found.cards[0].id == "boots"  # what was found comes first


def test_an_owned_item_that_can_no_longer_be_given_cannot_be_put_on() -> None:
    card = page(CATALOGUE, (), Save(owned={"boots": "magic"})).cards[0]
    assert (card.id, card.wearable) == ("boots", False)


def test_a_worn_item_is_given_to_you_alone_and_only_when_it_is_offered() -> None:
    owned = {"stave": "epic"}
    worn = items.in_battle(CATALOGUE, EVERY, owned, ("stave",))
    assert worn == (("stave", "epic"),)
    assert items.in_battle(CATALOGUE, (), owned, ("stave",)) == ()
    effects = items.effects_of(CATALOGUE, worn)
    you, enemy = battle_of(battle(), LIVE, 1, Yours(effects=effects)).players
    assert set(effects) <= set(you.effects)
    assert not set(effects) & set(enemy.effects)


def test_the_record_holds_the_item_that_was_worn(tmp_path: Path) -> None:
    melee = table(tmp_path, Save(owned={"boots": "magic"}, worn=("boots",)))
    _ = melee.screen()
    _ = melee.play()
    _ = melee.pretend("won")
    assert [(each.item, each.rarity) for each in melee.kept().battles[0].taken.worn] == [("boots", "magic")]


def test_history_and_the_result_name_the_item(tmp_path: Path) -> None:
    desk = start.desk(None, tmp_path, POOL_FILE)
    assert desk.new_game().opened
    melee = desk.table()
    assert "items" not in {entry.id for entry in melee.screen().menu}
    names = {each.name for each in EVERY}
    for _ in range(60):  # a draw of an item comes by chance
        _ = melee.screen()
        _ = melee.play()
        match = melee.pretend("won")
        _ = melee.seen()
        said = [each.name for each in (*(f.paid for f in match.fallen), *match.paid) if each.kind == "item"]
        if said:
            assert set(said) <= names
            assert "items" in {entry.id for entry in melee.screen().menu}
            assert said[0] in melee.history().battles[0].items
            return
    pytest.fail("No item came in 60 wins.")


def test_the_pay_card_names_no_item_when_none_can_come() -> None:
    kinds = [share.kind for share in Cards(LIVE, PRICES).board(battle(), items=False).reward.shares]
    assert "item" not in kinds
    assert "item" in [share.kind for share in Cards(LIVE, PRICES).board(battle()).reward.shares]


def test_a_save_from_before_the_list_reads_and_keeps_its_drawn_items(tmp_path: Path) -> None:
    save_file.write(Save(items=(Item(1, "moderate", 0),)), tmp_path / "save")
    text = (tmp_path / "save").read_text().replace(',"id":"","rarity":""', "").replace(',"owned":{},"worn":[]', "")
    _ = (tmp_path / "save").write_text(text)
    read = save_file.read(tmp_path / "save").save
    assert read == Save(items=(Item(1, "moderate", 0),))


def test_an_item_with_nothing_written_for_it_is_not_one_the_script_gives() -> None:
    assert all(items.missing(item) for item in EVERY if item.unique and not item.main.effects)


def test_a_faster_research_takes_less_time() -> None:
    lines = {line.says: line for item in EVERY for line in item.lines}.values()
    found = [items.line_effects(line, 0) for line in lines]
    times = [each.value or 0 for effects in found for each in effects if each.do == "techs_time"]
    assert times
    assert all(0 < value < 1 for value in times)


def healing(start: float, effects: tuple[Effect, ...]) -> float:
    """Give how fast Monks heal after the script of these effects, from what the player had."""
    value = start
    for each in (command for effect in effects for command in commands(civs(), effect)):
        if isinstance(each, Change) and each.target == PLAYER_RESOURCES["monk_heal"]:
            match each.effect:
                case "cModResource":
                    value = each.value
                case "cMulResource":
                    value *= each.value
                case _:
                    value = max(value, each.value)
    return value


@pytest.mark.parametrize("start", [0.0, 2.0])  # nothing, and the bonus that the Byzantines give their team
def test_an_item_that_heals_faster_never_makes_healing_slower(start: float) -> None:
    for name in ("book", "beads"):
        item = items.by_name(CATALOGUE)[name]
        for rarity in ("epic", "legendary"):
            assert healing(start, items.effects_at(item, rarity)) > max(start, 1.0), (name, rarity)


def test_every_unit_with_an_elite_form_has_its_upgrade_in_the_group_of_technologies() -> None:
    found = civs()
    elite = {re.sub(r" (\(.*\)|Original)$", "", name) for name in found.things if name.startswith("Elite ")}
    assert elite <= set(found.groups["technologies"].technologies)


def all_but(name: str) -> dict[str, str]:
    """Own every item at its best, and this one in Normal."""
    return {each.id: each.versions[-1] for each in EVERY} | {name: "normal"}


def test_the_certain_item_is_one_that_can_still_get_better() -> None:
    owned = all_but("boots")
    for seed in range(1, 30):
        save = replace(Save(rolls=seed), dry=ALWAYS.item_certain_after, owned=owned)
        save = progress.start(progress.roll_next(save, LIVE, PRICES, Setup(seed, "easiest")))
        after, paid = progress.settle(save, Result(save.mark, won=True), PRICES, EVERY)
        assert any(each.item and each.item.id == "boots" for each in paid), seed
        assert items.rank(after.owned["boots"]) > items.rank("normal")


def test_the_certain_item_is_not_promised_when_none_can_get_better(tmp_path: Path) -> None:
    owned = {each.id: each.versions[-1] for each in EVERY}
    melee = table(tmp_path, Save(dry=10, owned=owned))
    board = melee.screen().board
    assert board
    assert "item" not in [share.kind for share in board.reward.shares]


def test_the_table_names_the_item_that_is_on(tmp_path: Path) -> None:
    melee = table(tmp_path, Save(owned={"boots": "magic"}, worn=("boots",)))
    assert "Marching Boots" in melee.screen().own.items


def test_a_second_press_on_improve_does_not_pay_twice(tmp_path: Path) -> None:
    melee = table(tmp_path, Save(owned={"stave": "normal"}, purse={"shards:Franks": 100}))
    _ = melee.improve("stave", "normal")
    once = melee.kept()
    _ = melee.improve("stave", "normal")  # sent before the page showed the first
    assert melee.kept() == once
    assert once.owned == {"stave": "magic"}


def test_the_improve_row_names_the_line_that_is_gained() -> None:
    card = page(CATALOGUE, EVERY, Save(owned={"stave": "rare"})).cards[0]
    better = page(CATALOGUE, EVERY, Save(owned={"stave": "epic"})).cards[0]
    assert len(better.lines) == len(card.lines) + 1
    assert better.lines[-1] in card.next


def test_a_wonder_is_a_building() -> None:
    assert "Wonder" in civs().groups["listed_buildings"].things


def test_the_discounts_of_items_end_at_the_cap_with_all_others() -> None:
    catalogue = load_civs()
    worn = tuple((each.id, each.versions[-1]) for each in CATALOGUE.items if not items.missing(each))
    cheap = Effect("times", stat="food_cost", on=("@villagers",), value=0.3)
    effects = (*items.effects_of(CATALOGUE, worn), cheap)
    found = [command for each in effects for command in commands(catalogue, each)]
    costs = {str(ATTRIBUTES[f"{each}_cost"]) for each in ("food", "wood", "gold", "stone")}
    factors: dict[tuple[int, str], float] = {}
    for each in caps.capped(found, player=True, population=100):
        if isinstance(each, Change) and each.effect == "cMulAttribute" and each.what in costs:
            factors[each.target, each.what] = factors.get((each.target, each.what), 1.0) * each.value
    least = 1 - caps.load().discount_player / 100
    assert min(factors.values()) == pytest.approx(least)
