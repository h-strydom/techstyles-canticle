"""Two units on one button of one building hide each other, so neither a plan nor a battle takes both."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import PRICES
from run_rules import RULES
from test_session import player_folder

from crucible.civs.load import load
from crucible.give import elite
from crucible.give.commands import UndeliverableError
from crucible.give.versions import of_versions
from crucible.melee import save_file
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Enemy, Rolled, Side
from crucible.melee.pool import Opponent, Pool
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.save import Save
from crucible.mixing import have
from crucible.mixing.model import Mix, Mixing, Swap
from crucible.mixing.places import standing
from crucible.mixing.stock import unproven
from crucible.run.model import Run
from crucible.run.picks import cards
from crucible.run.rules import Rules
from crucible.scenario_file import write
from crucible.screen.civs import Civs
from crucible.screen.melee import Melee
from crucible.session import Session

# Both are trained at the Archery Range.
_BOTH = (("jurchens/grenadier", "normal"), ("wei/xianbei_raider", "normal"))


def test_a_plan_refuses_two_units_on_one_button() -> None:
    with pytest.raises(UndeliverableError):
        _ = of_versions(load(), _BOTH)


def test_a_battle_refuses_two_units_on_one_button(tmp_path: Path) -> None:
    rolled = Rolled(1, 1, DIFFICULTIES[0], 0, Side.APART, (Enemy("Franks"),))
    battle = replace(battle_of(rolled, Pool(), 7), pieces=_BOTH)

    with pytest.raises(UndeliverableError):
        write(battle, tmp_path / "battle.aoe2scenario")


@pytest.mark.parametrize(
    "both",
    [
        (("poles/winged_hussar", "normal"), ("lithuanians/winged_hussar", "normal")),  # one unit
        (("jurchens/grenadier", "normal"), ("italians/condottiero", "normal")),  # two buildings
    ],
)
def test_one_unit_twice_or_two_buildings_are_taken(both: tuple[tuple[str, str], ...]) -> None:
    assert of_versions(load(), both)


# The Armenians have two unique units, and both borrowed ones are trained at the Castle. A player has one swap today;
# upgrades are to open more.
_RATHA = Swap("armenians/composite_bowman", "bengalis/ratha")
_KONNIK = Swap("armenians/warrior_priest", "bulgarians/konnik")
_PLAYER = ("Armenians", "Bengalis", "Bulgarians")


def _screen(folder: Path, mixing: Mixing) -> Civs:
    save_file.write(Save(mixing=mixing), folder / "save.json")
    session = Session(None)
    stock = unproven(load())
    return Civs(Melee(session, Pool((Opponent("Franks"),)), PRICES, folder / "save.json", stock=stock, draw=lambda: 1))


def test_the_second_unit_is_refused_with_a_reason(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(have, "MORE_SWAPS", 1)
    civs = _screen(tmp_path, Mixing("Armenians", unlocked=_PLAYER))
    _ = civs.swap(_RATHA.base, _RATHA.piece)

    with pytest.raises(ValueError, match="button"):
        _ = civs.swap(_KONNIK.base, _KONNIK.piece)


def test_a_run_deals_no_card_that_would_hide_a_unit() -> None:
    catalogue = load()
    mixing = Mixing("Armenians", (Mix("Armenians", swaps=(_RATHA,)),), unlocked=_PLAYER)
    rules = Rules(Pool(), PRICES, RULES.run, unproven(catalogue))
    dealt = [
        card
        for seed in range(60)
        for card in cards(rules, Run(seed, "", (), mixing=mixing))
        if card.base == _KONNIK.base
    ]

    trained = (catalogue.piece(card.piece).versions["normal"][0].on for card in dealt)
    assert not [units for units in trained if (found := catalogue.elite_of(units)) and found.at == elite.CASTLE]


def test_a_save_that_holds_both_puts_only_one_into_a_battle() -> None:
    mixing = Mixing("Armenians", (Mix("Armenians", swaps=(_RATHA, _KONNIK)),), unlocked=_PLAYER)

    places = standing(unproven(load()), mixing, mixing.of("Armenians"))

    borrowed = [each.piece.key for each in places if each.piece.key != each.own.key]
    assert borrowed == [_KONNIK.piece]  # of two swaps the later one counts


def test_the_last_net_at_play_says_the_fault_and_does_not_break(tmp_path: Path) -> None:
    profile = player_folder(tmp_path / "player")
    rolled = Rolled(1, 1, DIFFICULTIES[0], 0, Side.APART, (Enemy("Franks"),))
    battle = replace(battle_of(rolled, Pool(), 7), pieces=_BOTH)

    view = Session(profile.folder).play(battle=battle)

    assert view.error
