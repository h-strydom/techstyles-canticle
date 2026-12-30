"""What the review of the repairs for Kadesh and the Raid on Babylon found (#4309, #4308)."""

import re

import pytest
from mission_reading import MISSIONS, rules
from test_wave_leaves import LATE, Stand

from ror_missions.following import HOLDS
from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.our_scripts import script
from ror_missions.settings import all_settings

# Waves by land that leave although men of the last one are still out.
PASSING = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if (attack := his.get("attack"))
    and attack.get("how") != "skirmish"
    and not ("follows" in attack or attack.get("after") == "war")
    and mission in MISSIONS
]


# Who attacks only once he has seen the person.
WAITING = [
    (mission, number)
    for mission, number in PASSING
    if (attack := all_settings()[mission][str(number)].get("attack")) and attack.get("waits")
]


@pytest.mark.parametrize(("mission", "number"), WAITING)
def test_who_waits_to_see_you_attacks_once_he_does(mission: str, number: int) -> None:
    """The count of those who are out wrote over what he had seen, and his wave never left."""
    stand = Stand(script_for(load(MISSIONS[mission]), mission, number))
    for _ in range(3):
        stand.turn()
    stand.time = LATE
    for _ in range(4):
        stand.turn()
        if stand.picked:
            return
    raise AssertionError("No wave was picked.")


GROUPS = ("wave", "landing", "fleet", "errand", "thrower", "raid", "raid-two")


@pytest.mark.parametrize(("mission", "number"), PASSING)
def test_guards_have_a_group_of_their_own_and_still_come_home(mission: str, number: int) -> None:
    """Group 0: the way home and the clearing of doors leave out whoever has a number above it."""
    text = script_for(load(MISSIONS[mission]), mission, number)
    if "(up-create-group 0 0 c: guard)" not in text:
        return
    named = dict(re.findall(r"\(defconst (\S+) (-?\d+)\)", text))
    assert named["guard"] == "0"
    assert all(named.get(each) != "0" for each in GROUPS)


@pytest.mark.parametrize(("mission", "number"), [*PASSING, ("reign-of-the-hittites-2", 2)])
def test_a_mark_is_given_a_pass_after_the_group(mission: str, number: int) -> None:
    """The game counts a new group only when the script runs again."""
    for rule in _rules(mission, number):
        for group in ("guard", "raid", "raid-two"):
            if f"(up-create-group 0 0 c: {group})" in rule:
                assert f"(up-modify-group-flag 1 c: {group})" not in rule


@pytest.mark.parametrize(("mission", "number"), PASSING)
def test_those_out_join_only_once_the_new_wave_has_left(mission: str, number: int) -> None:
    """Remade in the same pass, the group may read as empty to who waits for it, and no wave leaves ever after."""
    mine = _rules(mission, number)
    (joined,) = (place for place, rule in enumerate(mine) if "(up-create-group 0 0 c: joined)" in rule)
    (pick,) = (place for place, rule in enumerate(mine) if "(up-create-group 0 0 c: wave)" in rule)
    assert "(goal gl-join 2)" in mine[joined]
    assert joined < pick


@pytest.mark.parametrize(("mission", "number"), PASSING)
def test_no_man_without_a_mark_can_be_taken_for_a_guard(mission: str, number: int) -> None:
    """Were a man of no group read as the guards' 0, every man would be a guard and no wave would ever leave.

    Until the script has seen at the start that nobody reads it, the number that is left out is one that nobody has.
    """
    mine = _rules(mission, number)
    text = "\n".join(mine)
    assert not re.search(r"(object-data-group-flag| 73) [!=]= guard\)", text)
    assert "(set-goal gl-guard-mark -9)" in text
    if "(up-create-group 0 0 c: guard)" not in text:
        return
    (trusts,) = (rule for rule in mine if "(set-goal gl-guard-mark guard)" in rule)
    assert "(up-compare-goal gl-watch-found < 1)" in trusts
    assert text.index("(set-goal gl-guard-mark -9)") < text.index("(set-goal gl-guard-mark guard)")
    marks = next(place for place, rule in enumerate(mine) if "(up-modify-group-flag 1 c: guard)" in rule)
    assert mine.index(trusts) < marks


def test_babylon_raids_on_easy_too() -> None:
    """The first raid of Easy is two men, and a raid had to be more than two."""
    picks = [each for each in _raid() if "(up-create-group 0 0 c: raid" in each]
    assert picks
    assert all("(up-compare-goal gl-raid-now c:> 1)" in each for each in picks)


def _rules(mission: str, number: int) -> list[str]:
    return rules(script_for(load(MISSIONS[mission]), mission, number))


def _stuck() -> list[str]:
    return [rule for rule in _rules("reign-of-the-hittites-3", 3) if "gl-stuck" in rule]


def test_who_fights_a_building_does_not_go_home() -> None:
    """A tower that shoots back stands more than 7 tiles off, and no soldier or villager need be near."""
    (near,) = (rule for rule in _stuck() if "up-filter-distance c: -1 c: 10" in rule)
    assert "up-get-search-state gl-stuck-found" in near
    assert "up-find-remote c: 903" in near  # Buildings,
    assert "up-find-remote c: 904" in near  # and villagers.
    mine = _stuck()
    resets = mine[mine.index(near) + 1]
    assert "gl-stuck-others > 0" in resets
    assert "(set-goal gl-stuck 0)" in resets
    home = next(place for place, rule in enumerate(mine) if "up-target-point gl-home-x" in rule)
    assert mine.index(resets) < home


def test_the_order_home_is_not_taken_back_in_the_same_pass() -> None:
    (home,) = (rule for rule in _stuck() if "up-target-point gl-home-x" in rule)
    assert "(set-goal gl-order 3)" in home


@pytest.mark.parametrize(("mission", "number"), PASSING)
def test_a_new_wave_leaves_nobody_of_the_last_one_without_orders(mission: str, number: int) -> None:
    mine = _rules(mission, number)
    (pick,) = (rule for rule in mine if "(up-create-group 0 0 c: wave)" in rule)
    assert "(up-modify-group-flag 0 c: wave)" not in pick  # Those out keep their mark,
    (joined,) = (rule for rule in mine if "(up-create-group 0 0 c: joined)" in rule)  # and join.
    assert "!= wave)" in joined
    his = all_settings()[mission][str(number)]
    attack = his.get("attack", {})
    if attack.get("how") == "ships" and "as_in_930" not in his:
        # The ships that are out fill the number of the new wave, so they are searched and not counted on top. The
        # limit of ships keeps all that he has far under what a group holds (ship_limit.py).
        assert "object-data-group-flag == wave" not in pick
        assert attack.get("size", [1, 1])[1] + his.get("guards", 0) + 4 < HOLDS
        return
    # A group holds 40: the new wave is cut to what fits, and waits where hardly anybody would fit.
    (cut,) = (place for place, rule in enumerate(mine) if "(up-modify-goal gl-wave-size g:- gl-cut)" in rule)
    (back,) = (place for place, rule in enumerate(mine) if "(up-modify-goal gl-wave-size g:+ gl-cut)" in rule)
    assert cut < mine.index(pick) < back
    assert any("gl-crowd-found c:> 28" in rule and "(set-goal gl-free 0)" in rule for rule in mine)


def _raid() -> list[str]:
    return _rules("reign-of-the-hittites-2", 2)


def test_each_raid_takes_new_men_and_has_an_end_of_its_own() -> None:
    mine = _raid()
    picks = [rule for rule in mine if "(up-create-group 0 0 c: raid" in rule]
    assert len(picks) == 2
    for rule in picks:
        assert "(up-remove-objects search-local object-data-group-flag > 0)" in rule or " 73 > 0)" in rule, rule
    for name in ("raid", "raid-two"):
        assert any(f"gl-ends-{name}" in rule and f"up-reset-group c: {name})" in rule for rule in mine), name


def test_raiders_who_stand_before_a_wall_go_home() -> None:
    mine = _raid()
    for name in ("raid", "raid-two"):
        assert [r for r in mine if f"gl-stuck-{name}" in r and f"up-reset-group c: {name})" in r], name


@pytest.mark.parametrize(("fact", "first", "most"), [(">= 3", 2, 4), ("== 2", 3, 6), ("<= 1", 3, 8)])
def test_the_levels_raid_in_different_numbers(fact: str, first: int, most: int) -> None:
    (rule,) = (r for r in _raid() if "set-goal gl-raid-size" in r and f"(difficulty {fact})" in r)
    assert f"(set-goal gl-raid-size {first})" in rule
    assert f"(set-goal gl-raid-most {most})" in rule


def test_a_few_go_only_when_a_wave_may_leave_and_the_size_comes_back() -> None:
    """Coup waits for a war: its first wave was 4 in place of 7."""
    mission, number = next(
        (mission, int(number))
        for mission, players in all_settings().items()
        for number, his in players.items()
        if his.get("attack", {}).get("after") == "war" and mission in MISSIONS
    )
    mine = _rules(mission, number)
    (lowers,) = (rule for rule in mine if "(up-modify-goal gl-short g:= gl-wave-size)" in rule)
    assert "(goal gl-begin 1)" in lowers
    assert any("(up-compare-goal gl-ready g:>= gl-short)" in rule for rule in mine)


@pytest.mark.parametrize(("mission", "number"), [("glory-of-greece-8", 2), ("reign-of-the-hittites-3", 3)])
def test_whether_a_man_without_a_mark_reads_0_is_asked_once_and_of_somebody(mission: str, number: int) -> None:
    """With no soldier there nobody reads 0, and 0 was trusted: at the start, or when all had fallen."""
    (trusts,) = (rule for rule in _rules(mission, number) if "(set-goal gl-guard-mark guard)" in rule)
    assert "(goal gl-watch-asked 1)" in trusts.partition("=>")[0]
    asks = [rule for rule in _rules(mission, number) if "(set-goal gl-watch-asked 1)" in rule]
    assert asks
    assert "(goal gl-watch-asked 0)" in asks[0]
    assert "(up-compare-goal gl-watch-found > 0)" in asks[0]


def test_a_stuck_wave_is_not_taken_apart_in_the_pass_of_the_next_pick() -> None:
    """Ramesses at Kadesh sent nobody after 14:48."""
    (stuck,) = (rule for rule in rules(script("general/stuck")) if "stuck-passes" in rule)
    assert "(up-compare-goal gl-left != 2)" in stuck
