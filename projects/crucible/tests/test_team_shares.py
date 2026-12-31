"""What a team effect gives reaches the allies of the one who has it, and nobody else."""

from dataclasses import replace
from math import prod

import pytest

from crucible.battle import Battle, Player
from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.civs.official import ATTRIBUTES
from crucible.give.commands import commands
from crucible.give.model import Change, Command
from crucible.give.script import script
from crucible.scenario_gifts import gifts_of

CATALOGUE = load()
TEAM = Effect("times", stat="work_rate", on=("Castle",), value=1.25, team=True)
OWN = Effect("times", stat="work_rate", on=("Stable",), value=1.5)


def _battle(*players: Player) -> Battle:
    return Battle(seed=1, mark=1, players=players)


def _targets(gifts: dict[int, list[Command]], player: int) -> list[int]:
    return sorted(
        each.target for each in gifts.get(player, []) if isinstance(each, Change) and each.target in (82, 101)
    )


def test_an_ally_gets_the_team_part_and_not_the_rest() -> None:
    battle = _battle(Player("Britons", 1, (OWN, TEAM)), Player("Franks", 1), Player("Goths", 2), Player("Celts", 2))

    gifts = gifts_of(CATALOGUE, battle)

    assert _targets(gifts, 1) == [82, 101]
    assert _targets(gifts, 2) == [82]
    assert _targets(gifts, 3) == _targets(gifts, 4) == []


def test_enemies_share_among_themselves() -> None:
    gifts = gifts_of(CATALOGUE, _battle(Player("Britons", 1), Player("Goths", 2, (TEAM,)), Player("Celts", 2)))

    assert (_targets(gifts, 1), _targets(gifts, 2), _targets(gifts, 3)) == ([], [82], [82])


def test_nobody_shares_in_a_free_for_all() -> None:
    gifts = gifts_of(CATALOGUE, _battle(Player("Britons", 1, (TEAM,)), Player("Goths", 2), Player("Celts", 3)))

    assert (_targets(gifts, 2), _targets(gifts, 3)) == ([], [])


def test_two_who_have_the_same_research_both_count_for_each_other() -> None:
    gifts = gifts_of(CATALOGUE, _battle(Player("Britons", 1, (TEAM,)), Player("Franks", 1, (TEAM,))))

    assert _targets(gifts, 1) == _targets(gifts, 2) == [82, 82]


def test_what_an_ally_gets_waits_for_the_age_of_the_one_who_has_it() -> None:
    (change,) = commands(CATALOGUE, Effect("times", stat="hit_points", on=("Knight",), value=1.2, from_age="castle"))
    assert isinstance(change, Change)

    text = script({2: [Change(2, change.effect, change.target, change.what, change.value, of=1)]}, {2: (0, 0)})

    assert "xsPlayerAttribute(1, cAttributeCurrentAge) >= 2.0" in text
    assert "xsPlayerAttribute(2, cAttributeCurrentAge)" not in text


def test_a_team_research_that_is_borrowed_can_now_be_given() -> None:
    for effect in CATALOGUE.piece("berbers/kasbah").versions["normal"]:
        assert commands(CATALOGUE, effect)


def test_what_an_ally_shares_counts_against_the_cap() -> None:
    cheap = Effect("times", stat="food_cost", on=("Spearman",), value=0.3)
    battle = _battle(Player("Britons", 1, (cheap,)), Player("Goths", 1, (replace(cheap, team=True),)))

    factors = [
        each.value
        for each in gifts_of(CATALOGUE, battle)[1]
        if isinstance(each, Change) and each.what == str(ATTRIBUTES["food_cost"]) and each.target == 93
    ]

    assert prod(factors) == pytest.approx(0.2)
