"""A match that ended without saying who won, as the game leaves it after a resignation or a quit."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import PRICES, battle
from real_reports import (
    DEFEATED,
    MARK,
    QUIT_AHEAD,
    QUIT_BEHIND,
    RESIGNED,
    RESIGNED_AMONG_EIGHT,
    RESIGNED_AMONG_EIGHT_MARK,
    WON,
)
from report_files import written
from test_screen import DUELS, FRANKS, saved, table
from test_session import player_folder

from crucible import game_folder, report
from crucible.melee import progress, save_file
from crucible.melee.model import Enemy
from crucible.melee.save import Save
from crucible.report import Outcome
from crucible.screen.melee import Melee
from crucible.session import SCENARIO, Session

LEFT = [RESIGNED, QUIT_AHEAD, QUIT_BEHIND]


@pytest.mark.parametrize(
    ("content", "outcome"),
    [(each, Outcome.NO_WINNER) for each in LEFT] + [(WON, Outcome.WON), (DEFEATED, Outcome.LOST)],
    ids=["resigned", "quit ahead", "quit behind", "won", "defeated"],
)
def test_what_the_game_wrote_is_read(content: bytes, outcome: Outcome) -> None:
    assert report.read(content, MARK).outcome is outcome


def test_a_resignation_while_the_others_play_on_is_a_defeat_by_itself() -> None:
    assert report.read(RESIGNED_AMONG_EIGHT, RESIGNED_AMONG_EIGHT_MARK).outcome is Outcome.LOST


def out(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[game_folder.Profile, Melee]:
    """A battle in the game, with the number that the real files carry."""
    monkeypatch.setattr(progress, "new_mark", lambda: MARK)
    profile = player_folder(tmp_path / "player")
    melee = table(tmp_path, profile.folder)
    _ = melee.screen()
    assert melee.play().state == "waiting"
    return profile, melee


def game_leaves(profile: game_folder.Profile, content: bytes) -> None:
    _ = profile.report(SCENARIO).write_bytes(content)


@pytest.mark.parametrize(("content", "paid"), [(RESIGNED, False), (QUIT_AHEAD, True)], ids=["nothing", "something"])
def test_it_can_be_taken_as_a_loss_which_pays_as_any_loss_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: bytes, paid: bool
) -> None:
    profile, melee = out(tmp_path, monkeypatch)
    game_leaves(profile, content)
    assert melee.match().state == "void"
    held = saved(tmp_path)
    _, as_a_loss = progress.settle(
        held, progress.Result(MARK, False, report.read(content, MARK).broken, "moderate"), DUELS
    )

    end = melee.take_loss()

    assert (end.state, bool(end.paid)) == ("lost", paid)
    assert [each.amount for each in end.paid] == [each.amount for each in as_a_loss]
    after = saved(tmp_path)
    assert (after.lost, after.playing, after.current) == (1, None, None)
    assert melee.take_loss() == end
    assert melee.seen().state == "none"
    assert melee.take_loss().state == "none"
    assert saved(tmp_path) == after


def running(mark: int) -> bytes:
    return written(mark, 30, 2, ((1, 1, 0, 0.0), (2, 1, 0, 0.5)))


@pytest.mark.parametrize(
    "content",
    [None, running(MARK), written(MARK + 1, 24, 2, ((1, 0, 0, 0.0), (2, 0, 0, 0.9)))],
    ids=["no report", "still running", "of another battle"],
)
def test_it_is_offered_only_when_a_report_of_this_battle_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: bytes | None
) -> None:
    profile, melee = out(tmp_path, monkeypatch)
    if content:
        game_leaves(profile, content)
    assert melee.take_loss().state in {"waiting", "playing"}
    assert saved(tmp_path).playing
    assert saved(tmp_path).lost == 0


def test_loaded_again_and_won_it_counts(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    profile, melee = out(tmp_path, monkeypatch)
    game_leaves(profile, RESIGNED)
    assert melee.match().state == "void"
    game_leaves(profile, running(MARK))  # started once more in the game
    assert melee.match().state == "playing"
    game_leaves(profile, WON)
    assert melee.match().state == "won"
    assert (saved(tmp_path).won, saved(tmp_path).lost) == (1, 0)


def test_the_app_writes_it_again_as_it_was(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    profile, melee = out(tmp_path, monkeypatch)
    game_leaves(profile, RESIGNED)
    _ = melee.match()
    as_it_was = saved(tmp_path).playing
    _ = melee.roll()  # another battle on the table does not change the one that was out

    assert melee.again().state == "waiting"
    assert saved(tmp_path).playing == as_it_was
    assert not profile.report(SCENARIO).exists()


def test_play_does_not_drop_it_without_a_word(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    profile, melee = out(tmp_path, monkeypatch)
    game_leaves(profile, QUIT_AHEAD)
    _ = melee.roll()
    before = saved(tmp_path).playing
    assert melee.play().state == "void"
    assert saved(tmp_path).playing == before


def test_it_is_still_offered_after_a_new_start_of_the_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    profile, _ = out(tmp_path, monkeypatch)
    game_leaves(profile, QUIT_AHEAD)
    assert table(tmp_path, profile.folder).take_loss().state == "lost"


@pytest.mark.parametrize(("content", "state"), [(WON, "won"), (DEFEATED, "lost"), (RESIGNED, "void")])
def test_giving_up_reads_the_report_once_more(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: bytes, state: str
) -> None:
    """The match may have ended since the last question."""
    profile, melee = out(tmp_path, monkeypatch)
    game_leaves(profile, running(MARK))
    assert melee.match().state == "playing"
    game_leaves(profile, content)
    assert melee.drop().state == state
    assert bool(saved(tmp_path).playing) == (state == "void")


def test_a_defeated_enemy_whom_you_broke_counts_as_fallen_in_a_loss(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """From the file of the game to the pay."""
    monkeypatch.setattr(progress, "new_mark", lambda: MARK)
    paid: list[int] = []
    for name, out_of_it in (("fought", 1), ("standing", 0)):
        profile = player_folder(tmp_path / name)
        (tmp_path / name / "save.json").parent.mkdir(exist_ok=True)
        three = replace(battle(3), enemies=tuple(Enemy(civ) for civ in ("Franks", "Goths", "Teutons")))
        save_file.write(Save(rolls=1, current=three), tmp_path / name / "save.json")
        melee = Melee(Session(profile.folder), FRANKS, PRICES, tmp_path / name / "save.json")
        assert melee.play().state == "waiting"
        others = tuple((2, 0, out_of_it, 0.9) for _ in range(2))
        game_leaves(profile, written(MARK, 500, 2, ((1, 0, 1, 0.0), *others, (2, 1, 0, 0.0))))
        end = melee.match()
        assert end.state == "lost"
        paid.append(sum(each.amount for each in end.paid))
    assert paid[0] > paid[1]
