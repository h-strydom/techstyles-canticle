"""What must not be possible: earning twice, earning cheaply, losing progress, and offering what was not seen."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import LIVE, POOL, PRICES

from crucible import __main__, only_one, window
from crucible.civs.model import Proof
from crucible.civs.offer import digest, fault
from crucible.melee import progress, save_file
from crucible.melee.model import Setup, Side
from crucible.melee.pool import Opponent, Pool, offered
from crucible.melee.roll import NothingToOfferError, roll
from crucible.melee.save import Save
from crucible.melee.view import view


def started(difficulty: str, seed: int = 1) -> Save:
    return progress.start(progress.roll_next(Save(), LIVE, PRICES, Setup(seed, difficulty)))


def test_an_earlier_load_is_not_paid_as_a_later_one() -> None:
    save = started("easiest")
    again = progress.start(progress.set_difficulty(save, "extreme"))
    assert again.mark != save.mark
    after, paid = progress.settle(again, progress.Result(save.mark, won=True), PRICES)
    assert paid == []
    assert after == again


def test_a_new_save_does_not_take_the_report_of_an_old_one() -> None:
    assert len({started("hard").mark for _ in range(20)}) == 20


def test_another_half_written_file_is_left_alone(tmp_path: Path) -> None:
    other = tmp_path / "melee.json.new"
    _ = other.write_text("half of another", encoding="utf-8")
    save_file.write(Save(), tmp_path / "melee.json")
    assert other.read_text(encoding="utf-8") == "half of another"


def test_a_second_program_does_not_start(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    opened: list[int] = []
    second: list[int] = []

    def show(_profile: Path | None) -> None:
        opened.append(1)
        if len(opened) == 1:
            second.append(__main__.main([]))

    monkeypatch.setattr(window, "show", show)
    said: list[str] = []
    monkeypatch.setattr(window, "say", said.append)
    assert __main__.main([]) == 0
    assert len(opened) == 1
    assert second == [3]
    assert "open already" in said[0]
    assert __main__.main([]) == 0  # the first one is closed, so the next may start


def test_a_folder_that_cannot_be_used_is_said(tmp_path: Path) -> None:
    _ = (tmp_path / "file").write_text("", encoding="utf-8")
    with pytest.raises(only_one.AlreadyRunningError, match="folder"), only_one.held(tmp_path / "file"):
        pass


@pytest.mark.parametrize(("difficulty", "opened"), [("easiest", 0), ("standard", 0), ("moderate", 1), ("hard", 1)])
def test_only_a_real_win_opens_potential(difficulty: str, opened: int) -> None:
    save = started(difficulty)
    save, _ = progress.settle(save, progress.Result(save.mark, won=True), PRICES)
    assert save.potential_max == opened


def test_duels_are_common_and_so_is_every_other_shape() -> None:
    found = [roll(POOL, PRICES, Setup(seed, "moderate")) for seed in range(5000)]
    shares = {
        "duel": sum(r.side is Side.ALONE and len(r.enemies) == 1 for r in found),
        "1v2": sum(r.side is Side.ALONE and len(r.enemies) == 2 for r in found),
        "1v3": sum(r.side is Side.ALONE and len(r.enemies) == 3 for r in found),
        "teams": sum(r.side is Side.ALLY for r in found),
        "ffa": sum(r.side is Side.APART for r in found),
    }
    assert 0.12 < shares["duel"] / 5000 < 0.18, shares
    assert all(count / 5000 > 0.05 for count in shares.values()), shares


@pytest.mark.parametrize(("match", "text"), [("", "match 1"), ("match 1", "match 10"), ("match 1", "rematch 1")])
def test_a_proof_names_a_whole_match(tmp_path: Path, match: str, text: str) -> None:
    _ = (tmp_path / "r.md").write_text(text + "\n", encoding="utf-8")
    assert fault(Proof("r.md", match, digest(())), (), tmp_path)


def test_a_test_pool_is_not_rolled_for_a_player() -> None:
    with pytest.raises(NothingToOfferError, match="seen"):
        _ = progress.roll_next(Save(), POOL, PRICES, Setup(1, "hard"))


def test_a_curse_rises_no_higher_than_was_seen() -> None:
    curse = next(each for each in POOL.modifiers if each.id == "war_drums")
    seen = Proof("r.md", "m", digest(curse.effects), level=1)
    pool = Pool((Opponent("Franks", seen=dict.fromkeys([curse.id], seen)), Opponent("Goths")), (curse,))
    found = [roll(pool, PRICES, Setup(seed, "hard", potential=9)) for seed in range(100)]
    assert all(c.level == 1 for r in found for e in r.enemies for c in e.curses)


def test_a_proof_at_the_end_of_a_sentence_counts(tmp_path: Path) -> None:
    _ = (tmp_path / "r.md").write_text("Seen in match 1.\n", encoding="utf-8")
    assert not fault(Proof("r.md", "match 1", digest(())), (), tmp_path)


def test_an_offered_curse_stops_at_the_level_that_was_seen(tmp_path: Path) -> None:
    _ = (tmp_path / "r.md").write_text("match 1\n", encoding="utf-8")
    endless = next(each for each in POOL.modifiers if each.id == "hardened")
    proof = Proof("r.md", "match 1", digest(endless.effects), level=4)
    found = offered(Pool((), (replace(endless, proof=proof),)), tmp_path)
    assert [each.levels for each in found.modifiers] == [4]


@pytest.mark.parametrize("players", range(2, 9))
def test_the_player_may_say_how_many_play(players: int) -> None:
    for seed in range(50):
        found = roll(LIVE, PRICES, Setup(seed, "hard", players=players))
        assert 1 + len(found.enemies) + bool(found.ally) == players


@pytest.mark.parametrize("players", [1, 9, 5])
def test_players_that_cannot_be_had_are_refused(players: int) -> None:
    small = replace(LIVE, opponents=LIVE.opponents[:2])
    with pytest.raises(NothingToOfferError):
        _ = roll(small, PRICES, Setup(1, "hard", players=players))


def test_the_view_for_the_screen_holds_no_points() -> None:
    for seed in range(100):
        rolled = roll(LIVE, PRICES, Setup(seed, "hard", potential=2))
        shown = repr(view(rolled, PRICES))
        assert "points" not in shown
        assert "worth" not in shown


def test_a_found_item_is_saved_with_what_it_is(tmp_path: Path) -> None:
    save = Save()
    for seed in range(40):
        save = progress.start(progress.roll_next(save, LIVE, PRICES, Setup(seed, "extreme")))
        save, _ = progress.settle(save, progress.Result(save.mark, won=True), PRICES)
    assert save.items
    assert {each.difficulty for each in save.items} == {"extreme"}
    assert "item" not in save.purse
    save_file.write(save, tmp_path / "melee.json")
    assert save_file.read(tmp_path / "melee.json").save == save
