"""Achievements: a condition on the battles that are kept, met once, and a buff that stays."""

from collections.abc import Sequence
from dataclasses import replace

import pytest
from feat_battles import fought, save_of
from melee_battles import battle, curse

from crucible.achievements.book import achievements
from crucible.achievements.conditions import NAMES, met
from crucible.achievements.held import accept, due, held
from crucible.melee.fought import Fought, Swapped, Taken
from crucible.melee.model import Chosen, Enemy, Rolled, Side
from crucible.melee.save import Save
from crucible.report import Tally
from crucible.report_numbers import KILLER

EVERY = {each.id: each for each in achievements()}
SEEN = frozenset(name for each in achievements() for name in each.needs)
CURSED = Rolled(1, 7, "moderate", 0, Side.ALONE, (Enemy("Civ 0", (curse(), curse(), curse())),))
REGICIDE = replace(battle(enemies=3, difficulty="hard"), goal="king")
OWN_GOAL = replace(battle(), boons=(Chosen("open_gates", "Open Gates", 1, 30), Chosen("peoples_guard", "x", 1, 30)))


def kings(*killers: int) -> Fought:
    players = (Tally(), *(Tally({KILLER: each}) for each in killers))
    return replace(fought(rolled=REGICIDE), players=players)


def hard(numbers: dict[str, int] | None = None) -> Fought:
    return fought(numbers, rolled=battle(difficulty="hard"))


def extreme(numbers: dict[str, int] | None = None) -> Fought:
    return fought(numbers, rolled=battle(difficulty="extreme"))


# For each, a battle that meets it and one that does not.
BATTLES: dict[str, tuple[Fought, Fought]] = {
    "untouched": (fought({"buildings_lost": 0}), fought({"buildings_lost": 1})),
    "royal_hunt": (fought(rolled=REGICIDE), fought(rolled=REGICIDE, won=False)),
    "shield_brother": (fought(rolled=replace(battle(enemies=2), ally="Goths", side=Side.ALLY)), fought()),
    "two_fronts": (fought(rolled=battle(enemies=2)), fought(rolled=battle(enemies=1))),
    "common_folk": (fought({"most_unique_units": 0}), fought({"most_unique_units": 1})),
    "faithful": (fought({"relics": 4, "relics_on_map": 4}), fought({"relics": 3, "relics_on_map": 4})),
    "outmatched": (fought(rolled=battle(enemies=3)), fought(rolled=battle(enemies=2))),
    "curse_breaker": (fought(rolled=CURSED), fought(rolled=CURSED, defeated=(False,))),
    "late_to_the_feast": (fought({"age": 2}), fought({"age": 3})),
    "unbroken": (hard({"buildings_lost": 0}), fought({"buildings_lost": 0})),
    "one_against_all": (fought(rolled=battle(enemies=7, difficulty="hard")), fought(rolled=battle(enemies=7))),
    "against_the_odds": (fought(rolled=battle(enemies=3, difficulty="hard")), fought(rolled=battle(enemies=3))),
    "king_taker": (kings(1, 1, 1), kings(1, 1, 2)),
    "eighth_wonder": (hard({"wonders_built": 1}), hard({"wonders_built": 0})),
    "silver_tongue": (hard({"conversions": 20}), hard({"conversions": 19})),
    "against_the_world": (
        fought(rolled=battle(enemies=7, difficulty="extreme")),
        fought(rolled=battle(enemies=7, difficulty="hardest")),
    ),
    "untouchable": (extreme({"buildings_lost": 0}), hard({"buildings_lost": 0})),
    "plain_steel": (extreme({"most_unique_units": 0}), extreme({"most_unique_units": 1})),
}


@pytest.mark.parametrize("name", BATTLES)
def test_a_battle_meets_its_condition_or_not(name: str) -> None:
    meets, misses = BATTLES[name]
    one = EVERY[name]
    assert met(one, save_of(meets))
    assert not met(one, save_of(misses))
    assert met(one, Save(run_battles=(replace(meets, run=5),)))


def run_of(
    *maps: str,
    difficulty: str = "extreme",
    cleared: bool = True,
    civ: str = "Goths",
    swaps: int = 0,
    seed: int = 9,
) -> tuple[Fought, ...]:
    taken = tuple(Taken(civ, (Swapped("a", "b", "normal"),) * swaps, each) for each in maps)
    return tuple(
        replace(
            fought(rolled=battle(difficulty=difficulty)),
            taken=each,
            run=seed,
            cleared=cleared and at + 1 == len(maps),
        )
        for at, each in enumerate(taken)
    )


MAPS = ("arabia", "arabia", "black-forest", "golden-pit", "arabia")


def runs_of(*civs: str) -> tuple[Fought, ...]:
    return tuple(each for seed, civ in enumerate(civs, 1) for each in run_of(*MAPS, civ=civ, seed=seed))


RUNS: dict[str, tuple[Sequence[Fought], Sequence[Fought]]] = {
    "home_ground": (run_of(*MAPS), (*run_of("arabia", "arabia", seed=1), *run_of("arabia", seed=2))),
    "own_goal": (
        (replace(fought(rolled=OWN_GOAL), run=1),),
        (replace(fought(rolled=replace(OWN_GOAL, boons=OWN_GOAL.boons[:1])), run=1),),
    ),
    "iron_crown": (run_of(*MAPS, difficulty="hard"), run_of(*MAPS, difficulty="moderate")),
    "true_colours": (run_of(*MAPS), run_of(*MAPS, swaps=1)),
    "three_banners": (runs_of("Goths", "Franks", "Huns"), runs_of("Goths", "Franks", "Goths")),
    "patchwork": (run_of(*MAPS, swaps=3), run_of(*MAPS, swaps=2)),
}


@pytest.mark.parametrize("name", RUNS)
def test_the_battles_of_runs_meet_what_asks_for_a_run(name: str) -> None:
    meets, misses = RUNS[name]
    assert met(EVERY[name], Save(run_battles=tuple(meets)))
    assert not met(EVERY[name], Save(run_battles=tuple(misses)))


@pytest.mark.parametrize("name", ["iron_crown", "true_colours", "patchwork"])
def test_a_run_that_was_not_finished_counts_for_none_that_asks_to_finish(name: str) -> None:
    assert not met(EVERY[name], Save(run_battles=run_of(*MAPS, swaps=3 if name == "patchwork" else 0, cleared=False)))


def test_the_first_crown_is_a_finished_run() -> None:
    assert not met(EVERY["first_crown"], Save())
    assert met(EVERY["first_crown"], Save(run_battles=run_of(*MAPS, difficulty="moderate")))


def test_each_has_a_condition_and_there_are_six_in_each_tier_and_one_more_on_hard() -> None:
    assert sorted(EVERY) == sorted(NAMES)
    assert [sum(each.tier == tier for each in EVERY.values()) for tier in range(4)] == [6, 6, 7, 6]


@pytest.mark.parametrize("name", [name for name, each in EVERY.items() if each.needs])
def test_a_battle_that_told_no_number_meets_nothing_that_asks_for_one(name: str) -> None:
    assert not met(EVERY[name], save_of(fought(rolled=battle(difficulty="extreme"))))
    assert not met(EVERY[name], save_of(fought({}, rolled=battle(difficulty="extreme"))))


def lowered(each: Fought, difficulty: str) -> Fought:
    return replace(each, rolled=replace(each.rolled, difficulty=difficulty))


@pytest.mark.parametrize("name", EVERY)
def test_a_battle_against_easier_enemies_than_the_row_meets_nothing(name: str) -> None:
    """Taking Kings from easy enemies won the King Taker."""
    one = EVERY[name]
    below = {1: "standard", 2: "moderate", 3: "hardest"}.get(one.tier)
    if name == "first_crown":
        meets: Sequence[Fought] = run_of(*MAPS)
    else:
        meets = RUNS[name][0] if name in RUNS else (replace(BATTLES[name][0], run=1),)
    assert met(one, Save(run_battles=tuple(meets)))
    if below:
        assert not met(one, Save(run_battles=tuple(lowered(each, below) for each in meets)))


def test_a_number_that_no_match_has_shown_is_not_used() -> None:
    save = save_of(fought({"buildings_lost": 0}))
    assert "untouched" not in {each.id for each in due(save, frozenset())}
    assert "untouched" in {each.id for each in due(save, SEEN)}


def test_what_was_met_waits_until_it_is_accepted_and_then_stays() -> None:
    save = save_of(fought(rolled=battle(enemies=2)))
    assert "two_fronts" in {each.id for each in due(save)}
    assert held(save) == ()
    once = accept(save, "two_fronts")
    assert [each.id for each in held(replace(once, battles=()))] == ["two_fronts"]
    assert "two_fronts" not in {each.id for each in due(once)}
    assert accept(once, "two_fronts") == once


def test_what_was_not_met_cannot_be_accepted() -> None:
    assert accept(Save(), "two_fronts") == Save()


@pytest.mark.parametrize(("ally", "holds"), [(1, True), (0, False)])
def test_the_relics_of_your_ally_count_as_yours(*, ally: int, holds: bool) -> None:
    one = fought({"relics": 3, "relics_on_map": 4})
    beside = replace(one, rolled=replace(one.rolled, ally="Goths"), players=(*one.players[:1], Tally({"relics": ally})))
    assert met(EVERY["faithful"], save_of(beside)) is holds


def test_the_wonder_is_on_the_page_though_no_match_counted_one_yet() -> None:
    assert not EVERY["eighth_wonder"].needs
