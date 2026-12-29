"""What the review of the repairs for Kadesh and the Raid on Babylon found (#4309, #4308)."""

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

# Waves by land that leave although men of the last one are still out.
PASSING = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if (attack := his.get("attack"))
    and attack.get("how") != "skirmish"
    and not ({"follows", "turns"} & set(attack) or attack.get("after") == "war")
    and mission in MISSIONS
]


def _rules(mission: str, number: int) -> list[str]:
    return rules(script_for(load(MISSIONS[mission]), mission, number))


def _stuck() -> list[str]:
    return [rule for rule in _rules("reign-of-the-hittites-3", 3) if "gl-stuck" in rule]


def test_who_fights_a_building_does_not_go_home() -> None:
    """A tower that shoots back stands more than 7 tiles off, and no soldier or villager need be near."""
    (near,) = (rule for rule in _stuck() if "up-filter-distance c: -1 c: 10" in rule)
    assert "up-find-remote c: 903" in near  # Buildings,
    assert "up-find-remote c: 904" in near  # and villagers.
    mine = _stuck()
    resets = mine[mine.index(near) + 1]
    assert "gl-found-others > 0" in resets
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
    # A group holds 40: the new wave is cut to what fits, and waits where hardly anybody would fit.
    (cut,) = (place for place, rule in enumerate(mine) if "(up-modify-goal gl-wave-size g:- gl-cut)" in rule)
    (back,) = (place for place, rule in enumerate(mine) if "(up-modify-goal gl-wave-size g:+ gl-cut)" in rule)
    assert cut < mine.index(pick) < back
    assert any("gl-found c:> 28" in rule and "(set-goal gl-free 0)" in rule for rule in mine)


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
