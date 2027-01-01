"""What the Feats page is given: the feats that can be counted and one of each civilisation, as they stand."""

from dataclasses import replace
from pathlib import Path

import pytest
from feat_battles import fought, save_of
from test_screen import sample_table

from crucible.achievements.book import achievements
from crucible.feats.book import BOOK
from crucible.feats.counts import NEEDS
from crucible.feats.pay import claim
from crucible.melee.save import Save
from crucible.mixing.model import Mixing
from crucible.screen import feats
from crucible.screen.feats import page

NOTHING_SEEN = replace(BOOK, seen=frozenset())


def test_a_feat_of_a_number_that_no_match_has_shown_is_not_on_the_page() -> None:
    unseen = {feat.name for feat in BOOK.feats if feat.counts in NEEDS}
    nothing = {card.name for card in page(Save(), NOTHING_SEEN).feats}
    everything = {card.name for card in page(Save(), replace(BOOK, seen=frozenset(NEEDS.values()))).feats}
    assert unseen
    assert nothing == everything - unseen


def test_a_feat_of_what_cannot_be_done_yet_is_not_on_the_page() -> None:
    all_seen = replace(BOOK, seen=frozenset(NEEDS.values()))
    shown = {card.name for card in page(Save(), all_seen).feats}
    closed = {feat.name for feat in BOOK.feats if feat.counts in ("runs_started", "runs_finished", "items")}
    assert len(closed) == 3
    assert shown == {feat.name for feat in BOOK.feats} - closed
    begun = Save(runs_started=1, owned={"quiver": "common"})
    assert closed <= {card.name for card in page(begun, all_seen).feats}


def test_a_card_says_how_far_its_feat_is_and_what_the_next_step_pays() -> None:
    victor = next(feat for feat in BOOK.feats if feat.id == "victor")
    save = claim(save_of(*(fought() for _ in range(12))), "victor")
    card = next(each for each in page(save, NOTHING_SEEN).feats if each.name == "Victor")
    assert (card.have, card.levels) == (12, len(victor.steps))
    assert card.reached == sum(step <= 12 for step in victor.steps)
    assert card.need == victor.steps[card.reached]
    assert str(card.need) in card.text
    assert not card.due
    assert card.pays == BOOK.reward(victor, card.reached).amount
    assert card.sign == "glory"


def test_a_card_with_a_reward_that_waits_says_what_was_done_and_the_whole_reward() -> None:
    save = save_of(*(fought() for _ in range(12)))
    card = next(each for each in page(save, NOTHING_SEEN).feats if each.name == "Victor")
    assert (card.id, card.due, card.need, card.text) == ("victor", True, 10, "Win 10 battles")
    assert card.pays == BOOK.glory[0] + BOOK.glory[1]


def test_a_click_pays_the_feat_and_the_menu_counts_what_waits(tmp_path: Path) -> None:
    melee = sample_table(tmp_path)
    assert melee.screen().board
    _ = melee.play()
    _ = melee.pretend("won")

    def waits() -> int:
        return next(each.waiting for each in melee.screen().menu if each.id == "feats")

    before = waits()
    assert before > 0
    kept, _ = melee.change(lambda save: claim(save, "victor"))
    assert kept.feats_paid["victor"] == (1,)
    assert waits() == before - 1


def test_a_feat_with_all_steps_reached_offers_no_pay() -> None:
    short = replace(NOTHING_SEEN, feats=tuple(replace(feat, steps=(1,)) for feat in BOOK.feats))
    card = next(each for each in page(claim(save_of(fought()), "victor", short), short).feats if each.name == "Victor")
    assert (card.reached, card.levels, card.need, card.pays) == (1, 1, 1, 0)


def test_only_civilisations_that_can_be_played_or_were_won_with_have_a_card_the_most_wins_first() -> None:
    assert [card.name for card in page(Save(mixing=Mixing(civ="Celts")), NOTHING_SEEN).civs] == ["Celts"]
    save = save_of(*(fought(civ="Franks") for _ in range(2)), fought(civ="Goths"))
    cards = page(replace(save, mixing=Mixing(civ="Celts")), NOTHING_SEEN).civs
    assert [card.name for card in cards] == ["Franks", "Goths", "Celts"]
    assert cards[0].have == 2
    assert cards[0].sign == "shard"
    assert cards[0].art == "franks"


def test_the_screen_offers_the_feats_once_a_battle_has_a_result(tmp_path: Path) -> None:
    melee = sample_table(tmp_path)
    assert "feats" not in {each.id for each in melee.screen().menu}
    assert melee.play().state != "none"
    assert melee.pretend("won").state == "won"
    assert "feats" in {each.id for each in melee.screen().menu}


def test_an_achievement_that_cannot_be_worked_on_yet_is_not_on_the_page() -> None:
    names = {card.name for card in page(Save(), NOTHING_SEEN).achievements}
    assert "Two Fronts" in names
    assert "Untouched" not in names  # its number was not shown
    assert "First Crown" not in names  # no run yet
    assert "First Crown" in {card.name for card in page(Save(runs_started=1), NOTHING_SEEN).achievements}
    every = replace(BOOK, seen=frozenset(name for each in achievements() for name in each.needs))
    assert len(page(Save(runs_started=1), every).achievements) == len(achievements())


def test_a_done_achievement_says_whether_a_battle_gives_it_yet(monkeypatch: pytest.MonkeyPatch) -> None:
    unproven = tuple(replace(each, seen="") for each in achievements())
    monkeypatch.setattr(feats, "achievements", lambda: unproven)
    save = Save(achieved=("against_the_world", "three_banners"))
    cards = {card.name: card for card in page(save, NOTHING_SEEN).achievements}
    assert (cards["Against the World"].done, cards["Against the World"].waits) == (True, True)
    assert (cards["Three Banners"].done, cards["Three Banners"].waits) == (True, False)
    assert not cards["Outmatched"].done
