"""What the Feats page is given: the feats that can be counted and one of each civilisation, as they stand."""

from dataclasses import replace
from pathlib import Path

from feat_battles import fought, save_of
from test_screen import sample_table

from crucible.feats.book import BOOK
from crucible.feats.counts import NEEDS
from crucible.melee.save import Save
from crucible.mixing.model import Mixing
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
    card = next(
        each for each in page(save_of(*(fought() for _ in range(12))), NOTHING_SEEN).feats if each.name == "Victor"
    )
    assert (card.have, card.levels) == (12, len(victor.steps))
    assert card.reached == sum(step <= 12 for step in victor.steps)
    assert card.need == victor.steps[card.reached]
    assert str(card.need) in card.text
    assert card.pays == BOOK.reward(victor, card.reached).amount
    assert card.sign == "glory"


def test_a_feat_with_all_steps_reached_offers_no_pay() -> None:
    short = replace(NOTHING_SEEN, feats=tuple(replace(feat, steps=(1,)) for feat in BOOK.feats))
    card = next(each for each in page(save_of(fought()), short).feats if each.name == "Victor")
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
