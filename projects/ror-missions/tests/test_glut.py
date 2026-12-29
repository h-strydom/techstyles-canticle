"""What lies unused becomes what is short (#4286).

Seen on Hard: in Siege in Canaan 6569 wood and 366 food to the end; in Naval Warfare the mirror of it, wood never above
135 and 2931 food; in Greece 2 no soldier beyond the largest wave while wood and gold lay there.
"""

import re

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings, presses, rome_id

CANAAN, NAVAL, GREECE = ("ascent-of-egypt-12", 2), ("ascent-of-egypt-10", 2), ("glory-of-greece-2", 2)
HARD = "(difficulty <= 1)"


def _rules(mission: str, number: int) -> list[str]:
    return rules(script_for(load(MISSIONS[mission]), mission, number))


@pytest.mark.parametrize(("mission", "number"), [CANAAN, NAVAL, GREECE])
def test_on_hard_villagers_leave_what_lies_unused_for_what_is_short(mission: str, number: int) -> None:
    mine = _rules(mission, number)
    for source, short in (
        *(("wood", "food"), ("food", "wood"), ("gold", "food"), ("gold", "wood")),
        *(("food", "gold"), ("wood", "gold")),  # The Raid on Babylon: no gold, with 8040 food and 4043 wood.
    ):
        facts = (HARD, f"({source}-amount > 1000)", f"({short}-amount < 500)")
        assert [r for r in mine if all(f in r for f in facts) and f"(set-goal gl-moved-{source}-{short} 1)" in r]


@pytest.mark.parametrize(("mission", "number"), [CANAAN, NAVAL, GREECE])
def test_no_farm_is_built_on_hard_while_food_piles_up(mission: str, number: int) -> None:
    farms = [r for r in _rules(mission, number) if f"(build {rome_id('Farm')})" in r or "(build farm-first)" in r]
    assert farms
    for rule in farms:
        assert "(or (food-amount < 1000) (difficulty >= 2))" in rule, rule


@pytest.mark.parametrize(("mission", "number"), [CANAAN, GREECE])
def test_on_hard_a_further_house_comes_before_the_room_runs_out(mission: str, number: int) -> None:
    mine = _rules(mission, number)
    facts = (HARD, "(wood-amount >= 1000)", "(housing-headroom < 10)", "(build house-first)")
    assert [r for r in mine if all(f in r for f in facts)]


def test_who_farms_all_mission_long_gets_no_food_faster() -> None:
    """The farmers of Lower Egypt in Farming stay where they are, so nothing moves his gatherers."""
    assert not [
        r
        for r in _rules("ascent-of-egypt-6", 2)
        if "gl-moved-" in r or ("(difficulty >= 2)" in r and "(food-amount < 1000)" in r)
    ]


@pytest.mark.parametrize(("mission", "number"), [CANAAN, GREECE])
def test_soldiers_wait_for_villagers_only_while_food_is_short(mission: str, number: int) -> None:
    """In Greece 2 nobody was trained beyond the largest wave: 29 of 36 villagers, and 780 food unused."""
    assert [r for r in _rules(mission, number) if "(food-amount >= 500)" in r and "(set-goal gl-spare-at 0)" in r]


ALL = [(mission, int(number)) for mission, players in all_settings().items() for number in players]


@pytest.mark.parametrize(("mission", "number"), ALL)
def test_everything_new_is_for_hard_alone(mission: str, number: int) -> None:
    for rule in _rules(mission, number):
        facts = rule.partition("=>")[0]
        if "(set-goal gl-spare-at 0)" in rule and "-amount" in facts:
            assert HARD in facts, rule
        if "gl-moved-" in rule and ("-amount > 1000)" in facts or "(build house-first)" in rule):
            assert HARD in facts, rule


@pytest.mark.parametrize(("mission", "number"), ALL)
def test_who_is_calm_keeps_the_economy_that_you_know(mission: str, number: int) -> None:
    """Trade, Coup and Holy Man: their attacks do not press, and they grew no larger by it."""
    if presses(all_settings()[mission][str(number)]):
        return
    text = "\n".join(_rules(mission, number))
    assert "(difficulty >= 2))" not in text
    assert "-amount > 1000)" not in text


@pytest.mark.parametrize(("mission", "number"), [CANAAN, GREECE])
def test_on_hard_who_moved_to_wood_or_gold_comes_back_only_well_above_it(mission: str, number: int) -> None:
    """Moved below 500 and back above 500, he moved 14 times in 35 minutes (the review, Rise of Rome 6)."""
    mine = _rules(mission, number)
    for source, short in (("food", "wood"), ("food", "gold")):
        backs = [r for r in mine if f"(goal gl-moved-{source}-{short} 1)" in r and f"({short}-amount > " in r]
        (hard,) = (r for r in backs if HARD in r)
        assert f"({short}-amount > 800)" in hard
        assert any("(difficulty >= 2)" in r and f"({short}-amount > 500)" in r for r in backs)


@pytest.mark.parametrize(("mission", "number"), [CANAAN, NAVAL, GREECE])
def test_on_hard_no_more_farms_are_built_than_villagers_go_to_food(mission: str, number: int) -> None:
    """Naval Warfare: up to 10 Farms with 14 villagers of whom seven cut wood, and no wood for twenty minutes."""
    mine = _rules(mission, number)
    for rule in (r for r in mine if "(build farm-first)" in r):
        assert "(or (up-compare-goal gl-farms g:< gl-farmers) (difficulty >= 2))" in rule, rule
    assert [r for r in mine if "(up-modify-goal gl-farmers s:* sn-food-gatherer-percentage)" in r]


@pytest.mark.parametrize(("mission", "number"), [CANAAN, NAVAL, GREECE])
def test_on_hard_what_is_gone_is_made_up_from_a_smaller_heap(mission: str, number: int) -> None:
    """Wood at 0 to 160 while food climbed from 400 to 1000, and nobody moved."""
    mine = _rules(mission, number)
    for source, short in (("food", "wood"), ("wood", "food")):
        facts = (HARD, f"({short}-amount < 150)", f"({source}-amount > 700)")
        assert [r for r in mine if all(f in r for f in facts) and f"(set-goal gl-moved-{source}-{short} 1)" in r]


def test_the_villagers_are_not_stopped_for_good_by_a_research_that_he_cannot_pay() -> None:
    """Naval Warfare had 14 villagers for seven minutes: they waited for Woodworking, and he had no wood for it."""
    mine = _rules(*NAVAL)
    stops = [r for r in mine if "up-research-status" in r and "(set-goal gl-saving 1)" in r]
    assert stops
    # Easy and Moderate are as before #4286: they wait until he has paid it.
    assert all("(or (up-compare-goal gl-time g:< gl-save-until) (difficulty >= 2))" in r for r in stops)


@pytest.mark.parametrize(("mission", "number"), [CANAAN, NAVAL, GREECE])
def test_on_hard_the_villagers_are_not_stopped_for_a_wave_while_food_lies(mission: str, number: int) -> None:
    """Naval Warfare: 14 of 22 villagers for seven minutes with 600 food, while the ships waited for wood."""
    stops = [r for r in _rules(mission, number) if "g:<= gl-next-wave" in r and "(set-goal gl-saving 1)" in r]
    assert stops
    assert all("(or (food-amount < 500) (difficulty >= 2))" in r for r in stops)


def _bounds(asked: str, rule: str) -> list[int]:
    return [int(str(found[1])) for found in re.finditer(asked, rule)]


@pytest.mark.parametrize(("mission", "number"), [CANAAN, NAVAL, GREECE])
def test_on_hard_who_moves_is_not_sent_back_at_once(mission: str, number: int) -> None:
    """Gone to wood with 500 gold, he came back below 300 a minute later, and left again (the third review)."""
    mine = _rules(mission, number)
    for rule in (r for r in mine if HARD in r):
        if not (moved := re.search(r"\(set-goal gl-moved-(\w+)-(\w+) 1\)", rule)):
            continue
        source, short = moved[1], moved[2]
        over = _bounds(rf"\({source}-amount > (\d+)\)", rule)[0]
        backs = [r for r in mine if f"(goal gl-moved-{source}-{short} 1)" in r]
        lows = [each for r in backs for each in _bounds(rf"\({source}-amount < (\d+)\)", r)]
        if _bounds(rf"\({short}-amount < (\d+)\)", rule)[0] > 100:  # The two steps of Hard alone.
            assert over - max(lows) >= 400, rule


AGED = ("the-first-punic-war-1", 2)  # His Iron Age costs 1000 food, and he has a wave to pay beside it.
UNPAID = "(up-research-status c: 103 < 2)"


def test_on_hard_the_food_of_an_age_keeps_its_farmers() -> None:
    """In the model he lost them at 717 food, and never had food and gold for the Iron Age at once (#4326)."""
    mine = _rules(*AGED)
    (due,) = (r for r in mine if "(set-goal gl-age-food 1)" in r)
    assert HARD in due
    assert UNPAID in due
    assert "(food-amount < 1000)" in due
    from_food = [r for r in mine if "(set-goal gl-moved-food-" in r.partition("=>")[2]]
    moves = [r for r in from_food if re.search(r"set-goal gl-moved-food-\w+ 1", r)]
    assert moves
    assert all("(goal gl-age-food 0)" in r for r in moves)
    back = [r for r in from_food if "(goal gl-age-food 1)" in r.partition("=>")[0]]
    assert len(back) == 2  # One for wood and one for gold.


def test_whoever_asks_for_no_age_keeps_no_food_for_one() -> None:
    assert not [r for r in _rules(*GREECE) if "gl-age-food" in r]


def test_on_hard_nobody_is_moved_back_at_once() -> None:
    """A move was taken back after a minute, again and again: more than two minutes pass now (#4326)."""
    mine = _rules(*CANAAN)
    (wait,) = (r for r in mine if "(up-modify-goal gl-back-at c:+ 90)" in r)
    assert HARD in wait
    back = [r for r in mine if "(set-goal gl-moved-wood-food 0)" in r and "food-amount" in r]
    assert back
    assert all("(up-compare-goal gl-time g:>= gl-back-at)" in r for r in back)


GUTIANS, DIFFICULTIES = ("reign-of-the-hittites-2", 5), ("", "(difficulty <= 1)", "(difficulty == 2)")


def test_a_weak_town_without_food_for_a_villager_takes_cutters_to_the_food() -> None:
    """Seen on Hard: at 6 to 9 villagers for seven minutes, food 14 to 34, while wood rose to 591 (#4326)."""
    mine = _rules(*GUTIANS)
    (starts,) = (r for r in mine if "(set-goal gl-starved 1)" in r)
    for fact in ("(goal gl-starved 0)", "(food-amount < 50)", "(wood-amount >= 300)"):
        assert fact in starts
    assert "(up-compare-goal gl-villagers g:< gl-villagers-wanted)" in starts
    assert "(up-modify-sn sn-food-gatherer-percentage c:+ 30)" in starts
    (ends,) = (r for r in mine if "(goal gl-starved 1)" in r)
    assert "(up-modify-sn sn-food-gatherer-percentage c:- 30)" in ends
    assert not [r for r in [starts, ends] if any(level in r for level in DIFFICULTIES[1:])]  # On every level.


def test_only_a_weak_town_has_the_plain_emergency() -> None:
    assert not [r for r in _rules(*GREECE) if "gl-starved" in r]


NAVY = ("ascent-of-egypt-10", 2)


def test_who_attacks_by_sea_gets_no_more_ships_than_one_wave_beyond_the_sheet() -> None:
    """Naval Warfare on Hard: with room for all, 19 warships stood there where the sheet says 9 (#4326)."""
    mine = _rules(*NAVY)
    (ships,) = (r for r in mine if "(up-modify-goal gl-more-2 g:+ gl-ships-out)" in r)
    assert HARD in ships
    assert "(up-modify-goal gl-ships-out g:min gl-largest)" in ships
    assert not [r for r in mine if "(up-modify-goal gl-more-2 g:+ gl-part)" in r]
    assert [r for r in mine if "(up-modify-goal gl-more-3 g:+ gl-part)" in r]  # His soldiers grow as before.
