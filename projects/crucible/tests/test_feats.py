"""Feats: worked out from the battles that are kept, and each step paid once."""

from dataclasses import replace
from pathlib import Path

from feat_battles import fought, save_of
from melee_battles import PRICES, battle, curse
from run_rules import RULES, opened, won
from test_melee_save import played

from crucible.achievements.book import achievements
from crucible.feats.book import BOOK, Book, Feat, load
from crucible.feats.counts import COUNTS, NEEDS, counted
from crucible.feats.pay import earned, paid, standing
from crucible.melee import progress, save_file
from crucible.melee.model import Enemy
from crucible.melee.save import Save
from crucible.report import Tally
from crucible.saves import transfer


def one_feat(*steps: int) -> Book:
    feat = Feat("victor", "Victor", "wins", "Win {} battles", "war_trophies", steps, "glory")
    return Book((feat,), (), glory=(5, 6, 7, 8), shards=(1,))


def wins(count: int) -> Save:
    return save_of(*(fought() for _ in range(count)))


def test_the_first_win_pays_with_its_result_and_only_once() -> None:
    save, result = played(Save())
    once, rewards = progress.settle(save, result, PRICES)
    steps = earned(save, once)
    assert "victor" in {each.feat.id for each in steps}
    battle_glory = sum(each.amount for each in rewards if each.kind == "glory")
    feat_glory = sum(each.pay.amount for each in steps if each.pay.kind == "glory")
    assert once.purse["glory"] == battle_glory + feat_glory
    again, _ = progress.settle(once, result, PRICES)
    assert again == once
    assert paid(once) == once


def test_steps_that_were_reached_before_the_feat_was_there_are_paid_together() -> None:
    before = wins(12)
    after = paid(before, one_feat(1, 10, 25))
    steps = earned(before, after, one_feat(1, 10, 25))
    assert [each.need for each in steps] == [1, 10]
    assert after.purse["glory"] == sum(each.pay.amount for each in steps)


def test_a_changed_list_pays_each_new_step_once_and_none_again() -> None:
    first = paid(wins(12), one_feat(1, 10))
    assert paid(first, one_feat(10)) == first
    between = paid(first, one_feat(1, 5, 10))
    assert [each.need for each in earned(first, between, one_feat(1, 5, 10))] == [5]  # put in below what was paid
    assert paid(between, one_feat(1, 5, 10)) == between
    assert paid(between, one_feat(1, 10)) == between
    more = paid(first, one_feat(1, 10, 12))
    assert [each.need for each in earned(first, more, one_feat(1, 10, 12))] == [12]
    assert paid(more, one_feat(1, 10)) == more
    assert paid(more, one_feat(1, 10, 12)) == more


def test_what_was_paid_stays_paid_in_the_file_and_after_an_import(tmp_path: Path) -> None:
    save = paid(wins(12))
    save_file.write(save, tmp_path / "save")
    read = save_file.read(tmp_path / "save").save
    assert read == save
    assert read is not None
    assert paid(read) == read
    imported = transfer.read(transfer.export(save))
    assert paid(imported) == imported


def test_a_civilisation_pays_its_own_shards_for_wins_with_it() -> None:
    save = paid(save_of(fought(civ="Franks"), fought(civ="Goths", won=False)))
    assert save.purse["shards:Franks"] > 0
    assert "shards:Goths" not in save.purse
    found = {each.feat.civ: each for each in standing(save, civs=("Franks", "Goths")) if each.feat.civ}
    assert (found["Franks"].have, found["Franks"].reached) == (1, 1)
    assert (found["Goths"].have, found["Goths"].reached) == (0, 0)


def test_a_number_that_was_not_recorded_counts_nothing() -> None:
    have = counted(
        save_of(fought(), fought({"kills": 30, "kills_cleared": 0, "explored": 70}), fought({"explored": 60}))
    )
    assert (have["kills"], have["explored_maps"], have["hours"]) == (30, 1, 0)


def test_what_is_counted_from_the_battles() -> None:
    cursed = replace(battle(), enemies=(Enemy("Civ 0", (curse(),)),))
    king = replace(battle(enemies=2), goal="king")
    four = battle(enemies=4, difficulty="hard")
    have = counted(
        save_of(
            fought(rolled=king, defeated=(True, False)),
            fought(rolled=four, defeated=(True,) * 4, length=3600),
            fought(won=False, defeated=(False,)),
            fought(rolled=cursed),
        )
    )
    expected = {"wins": 3, "streak": 2, "fallen": 6, "hard_wins": 1, "outnumbered": 1, "cursed": 1}
    assert {name: have[name] for name in expected} == expected
    assert have["hours"] == 1


def test_only_the_kings_that_you_killed_count() -> None:
    king = replace(battle(enemies=3), goal="king")
    who = (Tally(), Tally({"king_killed_by": 1}), Tally({"king_killed_by": 3}), Tally({"king_killed_by": 0}))
    told = replace(fought(rolled=king, defeated=(True,) * 3), players=who)
    before = fought({}, rolled=king, defeated=(True,))  # from before the killer was recorded
    assert counted(save_of(told, before))["kings"] == 1


def test_a_run_counts_when_it_starts_and_when_it_is_won() -> None:
    save = opened()
    for _ in range(len(RULES.run.rungs)):
        save = won(save)
    assert save.run is None
    have = counted(save)
    assert (have["runs_started"], have["runs_finished"]) == (1, 1)
    assert paid(save) == save  # paid with the last result of the run


def test_every_feat_of_the_book_can_be_counted_and_paid() -> None:
    assert len({each.id for each in BOOK.feats}) == len(BOOK.feats)
    assert min(BOOK.glory) >= 5  # the owner's rule: a smaller step is noise
    for feat in BOOK.feats:
        assert feat.counts in COUNTS
        assert list(feat.steps) == sorted(set(feat.steps))
        assert len(feat.steps) <= len(BOOK.glory)
    assert list(BOOK.civ_steps) == sorted(set(BOOK.civ_steps))
    assert len(BOOK.civ_steps) <= len(BOOK.shards)


def test_a_feat_of_a_number_that_no_match_has_shown_waits_for_it() -> None:
    feat = Feat("slayer", "Slayer", "kills", "Defeat {} units", "squires", (10,), "glory")
    unseen = Book((feat,), (), glory=(5,), shards=(1,))
    save = save_of(fought({"kills": 30, "kills_cleared": 0}))
    assert standing(save, book=unseen) == ()
    assert paid(save, unseen) == save
    seen = replace(unseen, seen=frozenset({"kills"}))
    after = paid(save, seen)  # with the next result after the match showed it
    assert [each.need for each in earned(save, after, seen)] == [10]
    assert [each.have for each in standing(after, book=seen)] == [30]


def test_the_shipped_numbers_count_only_with_a_result_that_names_them(tmp_path: Path) -> None:
    repository = Path(__file__).parents[3]
    assert load(repository=tmp_path).seen == frozenset()
    asked = {*NEEDS.values(), *(name for each in achievements() for name in each.needs)}
    assert load(repository=repository).seen <= asked


def test_what_a_goal_cleared_away_is_not_slain_or_razed() -> None:
    have = counted(
        save_of(
            fought({"kills": 40, "kills_cleared": 15, "razings": 9, "razings_cleared": 9}),
            fought({"kills": 99, "razings": 99}),  # nothing says what of these was cleared away
        )
    )
    assert (have["kills"], have["razings"]) == (25, 0)
