"""The Crown Shop: what is sold, what a level costs, and what each does where no other test says it."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import POOL, battle
from mixing_proofs import proven
from run_rules import RULES, only, opened

from crucible.civs.load import load
from crucible.civs.model import Piece
from crucible.give import buttons
from crucible.give.able import why_not
from crucible.give.model import Change
from crucible.give.take import effects_of
from crucible.melee import crown, glory, save_file
from crucible.melee.battle_of import battle_of
from crucible.melee.entries import CROWNS, GLORY, STORE, entries
from crucible.melee.model import Chosen, Enemy
from crucible.melee.pool import Opponent
from crucible.melee.save import Save
from crucible.melee.unlock import RefusedError
from crucible.melee.yours import Yours, yours
from crucible.mixing import beside, change
from crucible.mixing import have as has
from crucible.mixing.model import Mixing
from crucible.mixing.places import standing
from crucible.mixing.stock import Stock, unproven
from crucible.run import progress
from crucible.screen import run_crown, store
from crucible.screen.run import NUMERALS
from interface_art.keep import PICTURES

ALL = tuple(crown.upgrades().values())
CATALOGUE = load()
EVERY = frozenset(piece.civ for piece in CATALOGUE.pieces.values())


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def rich(**more: int) -> Save:
    return Save(purse={"crowns": 100}, upgrades=more)


def mine(save: Save) -> has.Have:
    return has.have(save.mixing, EVERY, save.upgrades, all_civs=True)


def _id(upgrade: crown.Upgrade) -> str:
    return upgrade.id


def test_the_list_is_the_owners_27_with_their_prices() -> None:
    assert len(ALL) == 27
    assert [sum(each.tab == tab for each in ALL) for tab in crown.TABS] == [10, 9, 8]
    # 263 with three levels of Unique Techs; the owner gave it five, and the last price repeats for the two.
    assert sum(sum(each.prices) for each in ALL) == 263 + 2 * 5
    assert all(len(each.prices) == len(each.levels) for each in ALL)


@pytest.mark.parametrize("upgrade", ALL, ids=_id)
def test_every_upgrade_has_its_picture_and_what_a_battle_is_given_can_be(upgrade: crown.Upgrade) -> None:
    assert upgrade.art in PICTURES
    for level in upgrade.effects:
        assert why_not(CATALOGUE, level) == ""


def test_a_real_save_is_sold_all_that_there_is_something_to_use_on() -> None:
    offered = {each.id for each in crown.offered(rich(), crown.Usable())}

    assert {"lives", "swaps", "all_in", "second_thoughts", "bans"} <= offered
    assert {"dawn_of_an_age", "two_hearths", "relic_hoard", "sharp_blades", "kindred_banners"} <= offered
    assert "old_soldiers" not in offered  # no script can give it
    # Nothing can be swapped before a match has shown that a piece can be taken away.
    assert not {"civ_bonuses", "unique_techs", "team_bonus", "deep_pockets", "grand_design", "finer_pieces"} & offered


def test_made_up_data_offers_all_that_can_be_given() -> None:
    offered = {each.id for each in crown.offered(rich(), crown.Usable(), sample=True)}

    assert offered == {each.id for each in ALL} - {"old_soldiers"}


def test_the_swaps_are_offered_once_the_game_can_take_a_piece_away(made_up: Stock) -> None:
    offered = {each.id for each in crown.offered(rich(), crown.Usable(made_up))}

    assert {"civ_bonuses", "unique_techs", "grand_design", "finer_pieces"} <= offered
    assert "team_bonus" not in offered  # its removal is the allies' too, which a person has to have seen


def test_the_shop_is_there_with_the_first_crown_and_after_the_glory_store() -> None:
    assert CROWNS not in entries(Save(purse={"glory": 1}))
    found = entries(Save(purse={"crowns": 1}))
    assert {STORE, CROWNS} <= set(found)
    assert GLORY not in entries(Save(purse={"crowns": 0}, upgrades={"lives": 1}))


def test_a_level_is_paid_in_crowns_and_ends_at_the_highest() -> None:
    save = crown.buy(rich(), "lives", crown.Usable())
    save = crown.buy(save, "lives", crown.Usable())

    assert (save.upgrades["lives"], save.purse["crowns"]) == (2, 100 - 3 - 6)
    with pytest.raises(RefusedError):
        _ = crown.buy(save, "lives", crown.Usable())
    with pytest.raises(RefusedError, match="Crowns"):
        _ = crown.buy(Save(purse={"crowns": 2}), "lives", crown.Usable())


@pytest.mark.parametrize("level", [1, 2, 3])
def test_second_thoughts_pays_the_glory_store_back_once_per_level(level: int) -> None:
    granary = glory.upgrades()["granary"]
    paid = granary.price(0) + granary.price(1)
    save = Save(purse={"glory": 7}, upgrades={"granary": 2, "second_thoughts": level, "lives": 1})

    back = crown.refund(save)

    assert back.purse["glory"] == 7 + paid * (50, 75, 100)[level - 1] // 100
    assert back.upgrades == {"second_thoughts": level, "lives": 1}
    again = replace(back, upgrades={**back.upgrades, "granary": 2})
    with pytest.raises(RefusedError):
        _ = crown.refund(again)
    if level < 3:
        assert crown.refund_of(replace(again, upgrades={**again.upgrades, "second_thoughts": level + 1}))


def test_the_levels_and_the_refund_live_through_the_file(tmp_path: Path) -> None:
    mix = replace(Mixing().of("Britons"), added=("franks/foragers",), twice="britons/shepherds", lost="Paladin")
    save = Save(upgrades={"lives": 1, "lost_arts": 1}, refunded=2, mixing=Mixing(mixes=(mix,)))
    save_file.write(save, tmp_path / "save.json")

    found = save_file.read(tmp_path / "save.json").save

    assert found == save


def test_the_levels_of_the_shop_open_your_civs() -> None:
    bought = {"unique_techs": 5, "civ_bonuses": 9, "lost_arts": 1}
    found = has.have(Mixing(), EVERY, bought)

    assert (found.levels.unique_techs, found.levels.civ_bonuses, found.lost_arts, found.any_age) == (5, 3, True, True)


def _start_of_age(save: Save) -> float:
    found = battle_of(battle(), POOL, 1, crown.with_crowns(Yours(), save))
    return max((each.value or 0 for each in found.players[0].effects if each.do == "start_age"), default=0)


def test_the_battle_upgrades_go_to_you_alone() -> None:
    save = Save(upgrades={"dawn_of_an_age": 1, "two_hearths": 1, "relic_hoard": 2, "sharp_blades": 1})
    mine_ = crown.with_crowns(Yours(), save)

    assert _start_of_age(save) == 1
    assert mine_.builds == ("Town Center",)
    found = battle_of(battle(), POOL, 1, mine_)
    assert ("town center", 1) in [(kind.value, player) for kind, player in found.stands]
    assert sum(each.value or 0 for each in found.players[0].effects if each.do == "relics_at_home") == 2
    assert all(not player.effects for player in found.players[1:])


def test_sharp_blades_adds_to_the_attack_that_a_unit_has_and_at_first_not_to_siege() -> None:
    first, second = (crown.upgrades()["sharp_blades"].effects[at] for at in (0, 1))
    melee, pierce = first

    assert "Militia" in melee.on
    assert "Militia" not in pierce.on
    assert "Archer" in pierce.on
    assert "Archer" not in melee.on
    assert melee.but == ("@siege",)
    assert not second[0].but


def test_the_shields_add_both_armours() -> None:
    last = crown.upgrades()["hard_shields"].effects[2]

    assert [(each.damage_class, each.value) for each in last] == [("melee", 2), ("pierce", 2)]


def test_deep_pockets_wears_more_items() -> None:
    assert [crown.listed(Save(upgrades={"deep_pockets": at})).rules.slots for at in (0, 1, 2)] == [1, 2, 3]


def test_kindred_banners_lets_the_ally_play_one_of_your_civilizations(made_up: Stock) -> None:
    save = Save(mixing=Mixing(unlocked=("Franks",)), upgrades={"kindred_banners": 1})
    rolled = replace(battle(), ally="Goths")

    pool = tuple(Opponent(civ) for civ in sorted(EVERY))
    assert crown.with_kindred(rolled, Save(mixing=save.mixing), pool).ally == "Goths"
    found = crown.with_kindred(rolled, save, pool)
    assert found.ally == "Franks"
    ally = crown.ally_of(found, save, made_up)
    assert ally
    assert ally.civ == "Franks"
    assert battle_of(found, POOL, 1, None, ally).players[1].commands == ally.commands


def _with_units(made_up: Stock) -> Stock:
    """Add units, which the made-up proofs have none of: a unit is offered only once a match has trained it."""
    could = unproven(made_up.catalogue)
    units = {(key, version) for key, version in could.offered if made_up.catalogue.pieces[key].slot == "unit"}
    return replace(made_up, offered=made_up.offered | units, removable=made_up.removable | could.removable)


def test_second_guard_adds_a_unit_beside_your_own(made_up: Stock) -> None:
    made_up = _with_units(made_up)
    save = rich(second_guard=1, grand_design=3)

    with pytest.raises(ValueError, match="Not open"):
        _ = beside.add(rich(), made_up, mine(rich()), "unit", "goths/huskarl")
    key = next(
        key
        for key, _ in sorted(made_up.offered)
        if key.split("/")[0] != "britons" and made_up.catalogue.pieces[key].slot == "unit"
        if not beside.lock(made_up, mine(save), save.mixing, "unit", key)
    )
    after = beside.add(save, made_up, mine(save), "unit", key)
    places = standing(made_up, after.mixing, after.mixing.of("Britons"))
    assert [each.piece.key for each in places if each.added] == [key]
    assert yours(after.mixing, made_up).commands
    gone = beside.add(after, made_up, mine(save), "unit", "")
    assert gone.mixing.mixes == ()


def test_a_team_bonus_is_kept_and_one_added_that_the_allies_get_too(made_up: Stock) -> None:
    low, high = rich(team_bonus=1, grand_design=3), rich(team_bonus=2, grand_design=3)
    teams = [k for k, _ in sorted(made_up.offered) if made_up.catalogue.pieces[k].slot == "team"]
    key = next(
        k
        for k in teams
        if not k.startswith("britons/") and not beside.lock(made_up, mine(high), high.mixing, "team", k)
    )

    assert beside.lock(made_up, mine(low), low.mixing, "team", key) == change.NOT_OPEN
    after = beside.add(high, made_up, mine(high), "team", key)
    found = yours(after.mixing, made_up).commands
    assert found
    assert all(getattr(each, "shared", True) for each in found)


def _doubled(made_up: Stock, save: Save) -> str:
    own = (each.key for each in made_up.own("Britons") if each.slot == "bonus")
    return next(k for k in own if not beside.twice_lock(made_up, mine(save), save.mixing, k))


def test_twice_blessed_gives_an_own_bonus_a_second_time(made_up: Stock) -> None:
    save = rich(twice_blessed=1, grand_design=3)
    base = _doubled(made_up, save)
    assert not yours(save.mixing, made_up).commands

    after = beside.twice(save, made_up, mine(save), base)

    assert yours(after.mixing, made_up).commands
    assert beside.twice(after, made_up, mine(save), base).mixing.mixes == ()
    with pytest.raises(ValueError, match="Not open"):
        _ = beside.twice(rich(), made_up, mine(rich()), base)


def test_a_lost_art_is_opened_in_the_imperial_age_and_only_one_that_you_lack(made_up: Stock) -> None:
    save = rich(lost_arts=1)

    after = beside.lost_art(save, made_up, mine(save), "Paladin")

    [command] = yours(after.mixing, made_up).commands
    assert isinstance(command, Change)
    assert (command.age, command.value) == (3, 1)
    with pytest.raises(ValueError, match="cannot"):
        _ = beside.lost_art(save, made_up, mine(save), "Atheism")


def test_a_run_offers_what_was_bought_and_no_more() -> None:
    save = opened()
    assert save.run
    assert run_crown.actions(save, RULES, NUMERALS) == ()

    bought = {"swaps": 1, "retheme": 1, "bans": 1, "first_boon": 1, "all_in": 1}
    run = replace(save.run, upgrades=bought)

    found = {each.id: each for each in run_crown.actions(replace(save, run=run), RULES, NUMERALS)}
    assert set(found) == set(bought)
    swapped = run_crown.use(replace(save, run=run), RULES, "swaps", "0")
    assert swapped.run
    assert "swaps" not in {each.id for each in run_crown.actions(swapped, RULES, NUMERALS)}
    started = progress.play(replace(save, run=run), RULES)
    assert started.run
    assert {each.id for each in run_crown.actions(started, RULES, NUMERALS)} == {"all_in"}


def test_a_new_theme_where_there_is_no_other_is_said_and_uses_nothing_up() -> None:
    lone = only("horde")
    save = opened(rules=lone)
    assert save.run
    save = replace(save, run=replace(save.run, upgrades={"retheme": 1}))

    with pytest.raises(ValueError, match="theme"):
        _ = run_crown.use(save, lone, "retheme", "")


def test_an_ally_of_your_own_civilization_keeps_the_team_bonus_that_you_swapped(made_up: Stock) -> None:
    # A removal from allies is a record of its own, which the made-up proofs do not have.
    could = unproven(made_up.catalogue).removable
    made_up = replace(made_up, removable=made_up.removable | could)
    teams = {piece.civ: key for key in sorted(could) if (piece := made_up.catalogue.pieces[key]).slot == "team"}
    civ, own = next(iter(sorted(teams.items())))
    save = replace(rich(team_bonus=1, grand_design=3), mixing=Mixing(civ=civ, main=civ))
    swapped = next(
        change.swap(save, made_up, mine(save), own, key)
        for key, _ in sorted(made_up.offered)
        if made_up.catalogue.pieces[key].slot == "team" and made_up.catalogue.pieces[key].civ != civ
        if not change.lock(made_up, mine(save), save.mixing, own, key)
    )
    you = yours(swapped.mixing, made_up)
    others = battle_of(replace(battle(), ally="Nobody Else"), POOL, 1, you).players[0].commands

    found = battle_of(replace(battle(), ally=civ), POOL, 1, you).players[0].commands

    taken = [a for a, b in zip(others, found, strict=True) if a != b]
    assert taken
    assert all(isinstance(each, Change) and each.shared for each in taken)
    # What stands in its place is the allies' too, whoever they are.
    assert any(isinstance(each, Change) and each.shared for each in found)


def _unshown(made_up: Stock, *keys: str) -> Stock:
    """Give the stock with the Normal version of these pieces never shown, and their removal shown all the same."""
    return replace(
        made_up, offered=made_up.offered - {(key, "normal") for key in keys}, removable=made_up.removable | set(keys)
    )


def _technologies(made_up: Stock, civ: str = "Britons") -> dict[str, str]:
    return {each.age: each.key for each in made_up.own(civ) if each.slot == "technology"}


def test_an_age_is_not_moved_of_a_technology_that_no_match_showed_given(made_up: Stock) -> None:
    save = rich(unique_techs=5, grand_design=3)
    castle = _technologies(made_up)["castle"]
    stock = _unshown(made_up, castle)

    with pytest.raises(ValueError, match="Not seen working"):
        _ = change.set_age(save, stock, mine(save), castle, "imperial")


def test_a_moved_age_is_left_out_once_its_proof_is_gone(made_up: Stock) -> None:
    save = rich(unique_techs=4, grand_design=3)
    civ, ages = next(
        (civ, ages)
        for civ in sorted(EVERY)
        if len(ages := _technologies(made_up, civ)) == 2  # both ages, and each shown given
        if all((key, "normal") in made_up.offered for key in ages.values())
    )
    save = replace(save, mixing=Mixing(civ=civ, main=civ))
    stock = replace(made_up, removable=made_up.removable | set(ages.values()))
    moved = change.set_age(save, stock, mine(save), ages["castle"], "imperial")
    assert yours(moved.mixing, stock).commands

    later = _unshown(stock, ages["castle"])

    # Both go back, as one alone would leave two technologies of one age.
    assert not yours(moved.mixing, later).commands


def test_a_bonus_counts_once_again_when_its_proof_is_gone(made_up: Stock) -> None:
    save = rich(twice_blessed=1, grand_design=3)
    base = _doubled(made_up, save)
    after = beside.twice(save, made_up, mine(save), base)

    later = replace(made_up, offered=made_up.offered - {(base, "normal")})

    assert not yours(after.mixing, later).commands


def test_kindred_banners_picks_only_an_ally_that_passes_the_checks_of_the_roll() -> None:
    save = Save(mixing=Mixing(unlocked=("Franks", "Goths", "Huns")), upgrades={"kindred_banners": 1})
    rolled = replace(battle(), ally="Celts", globals=(Chosen("war_drums", "War drums", 1, 0),), goal="kill_the_king")
    fit: dict[str, None] = {"war_drums": None, "kill_the_king": None}
    pool = (
        Opponent("Franks", seen=fit),
        Opponent("Goths", seen={"war_drums": None}),  # never seen with the goal
        Opponent("Huns", seen={"kill_the_king": None}),  # nor this one with the global
    )

    picked = {crown.with_kindred(replace(rolled, seed=seed), save, pool).ally for seed in range(30)}
    assert picked == {"Franks"}
    against = replace(rolled, enemies=(Enemy("Franks"),))
    assert crown.with_kindred(against, save, pool).ally == "Celts"


def test_an_upgrade_for_runs_bought_while_a_run_is_open_says_that_it_is_for_the_next() -> None:
    before = rich(lives=1)
    run = replace(opened(), upgrades={"lives": 1}).run
    assert run

    def notes(save: Save) -> dict[str, str]:
        return {each.id: each.note for each in store.crown_shop(save, crown.Usable()).upgrades}

    held = replace(before, run=replace(run, upgrades={"lives": 1}))
    assert set(notes(held).values()) == {""}
    bought = replace(held, upgrades={"lives": 2, "swaps": 1, "second_thoughts": 1})
    said = notes(bought)
    assert (said["lives"], said["swaps"]) == ("From your next run", "From your next run")
    assert said["second_thoughts"] == ""
    assert set(notes(replace(bought, run=None)).values()) == {""}


def test_a_second_unique_unit_shares_the_free_button_of_the_castle_with_no_other(made_up: Stock) -> None:
    made_up = _with_units(made_up)
    save = rich(second_guard=1, grand_design=3)
    own = next(each.key for each in made_up.own("Britons") if each.slot == "unit")
    units = [
        key
        for key, _ in sorted(made_up.offered)
        if not key.startswith("britons/") and made_up.catalogue.pieces[key].slot == "unit"
    ]
    one, other = next(
        (one, other)
        for one in units
        for other in units
        if not change.lock(made_up, mine(save), save.mixing, own, one)
        and buttons.clash(made_up.catalogue, (*effects_of(_piece(one), "normal"), *effects_of(_piece(other), "normal")))
        and not beside.lock(made_up, mine(save), save.mixing, "unit", other)
    )
    swapped = change.swap(save, made_up, mine(save), own, one)
    beside_it = beside.add(save, made_up, mine(save), "unit", other)

    assert "one button" in beside.lock(made_up, mine(save), swapped.mixing, "unit", other)
    assert "one button" in change.lock(made_up, mine(save), beside_it.mixing, own, one)
    # A save that holds both all the same gives the one in your own slot.
    both = replace(swapped.mixing.of("Britons"), added=(other,))
    places = standing(made_up, swapped.mixing, both)
    assert not [each for each in places if each.added]
    assert [each.piece.key for each in places if each.own.key == own] == [one]


def _piece(key: str) -> Piece:
    return CATALOGUE.piece(key)
