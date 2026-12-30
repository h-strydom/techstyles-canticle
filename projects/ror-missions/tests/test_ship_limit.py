"""A town with a harbour owns no more warships than it has a use for (4344).

The person, 2026-12-29: "yellow overbuilds navy". Its next wave, its guards, the escort of a landing and two more. On
every
level, however rich it is.
"""

import re

import pytest
from mission_reading import MISSIONS, rules

from ror_missions import patrols, ship_limit
from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import Settings, all_settings, rome_id
from ror_missions.trickle import SHIPS


def _uses_ships(his: Settings) -> bool:
    by_sea = his.get("attack", {}).get("how") == "ships"
    return by_sea or "fleet" in his or his.get("landing", {}).get("escort", False)


LIMITED = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if "town" in his and "as_in_930" not in his and set(his.get("trains", {})) & SHIPS and _uses_ships(his)
]


def _rules(mission: str, number: int) -> list[str]:
    return rules(script_for(load(MISSIONS[mission]), mission, number))


@pytest.mark.parametrize(("mission", "number"), [("voices-of-babylon-2", 3), ("voices-of-babylon-4", 2)])
def test_who_is_perfect_as_he_was_attacks_as_in_930(mission: str, number: int) -> None:
    """The user calls The Tigris Valley and I Shall Return perfect."""
    assert not [r for r in _rules(mission, number) if "gl-ship-cap" in r or "gl-escort-far" in r]


@pytest.mark.parametrize(("mission", "number"), LIMITED)
def test_no_warship_is_trained_beyond_the_limit(mission: str, number: int) -> None:
    ships = {f"(train {rome_id(name)})" for name in SHIPS & set(all_settings()[mission][str(number)].get("trains", {}))}
    trains = [r for r in _rules(mission, number) if any(ship in r for ship in ships)]
    assert trains
    for rule in trains:
        assert "(up-compare-goal gl-ships g:< gl-ship-cap)" in rule, rule
        assert "(up-modify-goal gl-ships c:+ 1)" in rule, rule


@pytest.mark.parametrize(
    ("mission", "number", "beyond_the_wave"),
    [
        ("voices-of-babylon-7", 3, 5),  # A guard, the escort and two.
        ("ascent-of-egypt-10", 2, 3),
    ],
)
def test_the_limit_is_the_next_wave_and_what_else_has_a_use(mission: str, number: int, beyond_the_wave: int) -> None:
    mine = _rules(mission, number)
    assert [r for r in mine if f"(set-goal gl-ship-cap {beyond_the_wave})" in r]
    assert [r for r in mine if "(up-modify-goal gl-ship-cap g:+ gl-wave-size)" in r]
    counting = [r.partition("(defconst")[0] for r in mine if "gl-ship-cap" in r and "(train " not in r]
    assert counting
    assert not [r for r in counting if "difficulty" in r.partition("=>")[0] and "gl-ship-cap" in r]  # All levels.


def test_he_raises_no_more_docks_than_his_ships_need() -> None:
    """Babylon 2 on Hard had 4 Docks, and Egypt 10 is built to as many."""
    dock = f"(build {rome_id('Dock')})"
    assert len([r for r in _rules("ascent-of-egypt-10", 2) if dock in r and "gl-built" in r]) <= 3


def test_the_limit_is_written_in_the_numbers_of_the_game() -> None:
    """Names that a script does not turn into numbers make the game drop the whole file."""
    mine = [r for r in _rules("voices-of-babylon-7", 3) if "gl-ship" in r]
    assert mine
    assert not [r for r in mine if "search-local" in r or "warship-class" in r]


def test_the_ships_of_a_wave_are_ordered_only_shortly_before_it() -> None:
    mine = _rules("voices-of-babylon-7", 3)
    adding = [r for r in mine if "(up-modify-goal gl-ship-cap g:+ gl-wave-size)" in r]
    assert adding
    assert all("(up-compare-goal gl-ships-part g:>= gl-next-wave)" in r for r in adding)


def test_the_ships_that_are_out_fill_the_next_wave() -> None:
    """They were left out of it, and every wave was built anew."""
    mine = _rules("voices-of-babylon-7", 3)
    picking = [r for r in mine if "(up-create-group 0 0 c: wave)" in r]
    assert picking
    assert not [r for r in picking if "(up-remove-objects 1 73 == wave)" in r]


def test_its_search_shares_no_goal_with_the_patrol() -> None:
    """A search writes four goals, and the goals of one part are no other part's, also in other scripts."""
    patrol = {number + more for name, number in patrols.GOALS.items() for more in range(4 if "state" in name else 1)}
    assert not patrol & {ship_limit.OUT + more for more in range(4)}


def test_moving_the_transport_leaves_every_rule_whole() -> None:
    """What stood after its rule got a second `(defrule` in front, and the game takes no such script."""
    text = script_for(load(MISSIONS["voices-of-babylon-3"]), "voices-of-babylon-3", 4)
    bare = re.sub(";.*", "", text)
    assert bare.count("(defrule") == bare.count("=>")
    assert bare.count("(") == bare.count(")")
