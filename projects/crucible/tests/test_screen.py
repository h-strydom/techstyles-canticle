"""The Grand Melee as the screen asks for it, with a made-up report in the place of the game."""

from collections.abc import Iterator
from dataclasses import replace
from itertools import count
from pathlib import Path

import pytest
from melee_battles import LIVE, POOL_FILE, PRICES, battle, curse
from test_session import game_writes, mark_in, player_folder

from crucible.maps import make as maps
from crucible.melee import field_map, save_file
from crucible.melee.model import Enemy, Rolled, Setup, Side
from crucible.melee.pool import Opponent, Pool
from crucible.melee.roll import roll
from crucible.screen import gate, start, typescript
from crucible.screen.ahead import Ahead
from crucible.screen.board import Cards
from crucible.screen.melee import Melee
from crucible.screen.values import Match, Pretended
from crucible.session import SCENARIO, Session

FRANKS = Pool((Opponent("Franks"),))
DUELS = replace(PRICES, players={"2": 1}, globals={"0": 1}, boons={"0": 1}, curse_points=0)
GOTHS = Pool((Opponent("Goths"),))


def playable(seed: int) -> bool:
    try:
        _ = gate.battle_for(roll(FRANKS, DUELS, Setup(seed, "moderate")), 1)
    except gate.CannotPlayError:
        return False
    return True


def plain_seeds() -> Iterator[int]:
    """Give seeds whose battle the game can be given today."""
    return filter(playable, count(1))


def table(folder: Path, profile: Path | None = None, pool: Pool = FRANKS) -> Melee:
    seeds = plain_seeds()
    return Melee(Session(profile), pool, DUELS, folder / "save.json", draw=lambda: next(seeds))


def saved(folder: Path):
    found = save_file.read(folder / "save.json").save
    assert found
    return found


@pytest.mark.parametrize("won", [True, False])
def test_a_battle_is_paid_once_and_the_save_holds_it(tmp_path: Path, won: bool) -> None:
    profile = player_folder(tmp_path / "player")
    melee = table(tmp_path, profile.folder)
    first = melee.screen()
    assert first.board
    assert melee.play().state == "waiting"
    game_writes(profile, mark_in(profile), 1, 1, 2, 30, 0, 0)
    assert melee.play().state == "playing"  # pressed again: the running match is not replaced
    game_writes(profile, mark_in(profile), 0, 0, 1 if won else 2, 600, int(not won), int(won))

    end = melee.match()
    assert end.state == ("won" if won else "lost")
    assert melee.match() == end
    assert melee.drop() == end  # a result cannot be given up
    assert melee.seen().state == "none"
    purse = saved(tmp_path).purse
    # The report does not say yet how far the enemy was broken, so a loss pays nothing (#4296).
    assert bool(end.paid) is won
    assert purse.get("glory", 0) == sum(each.amount for each in end.paid if each.kind == "glory")
    assert (saved(tmp_path).won, saved(tmp_path).lost) == (int(won), int(not won))
    after = melee.screen()
    assert after.board
    assert after.board.number != first.board.number
    assert table(tmp_path).screen().wins.count == int(won)  # a new start of the app


def test_the_third_win_opens_a_run(tmp_path: Path) -> None:
    profile = player_folder(tmp_path / "player")
    melee = table(tmp_path, profile.folder)
    ends: list[Match] = []
    for _ in range(3):
        _ = melee.screen()
        _ = melee.play()
        game_writes(profile, mark_in(profile), 1, 1, 2, 30, 0, 0)
        _ = melee.match()
        game_writes(profile, mark_in(profile), 0, 0, 1, 600, 0, 1)
        ends.append(melee.match())
        _ = melee.seen()
    last = ends[-1].wins
    assert last
    assert (last.count, last.runs) == (last.of, 1)
    assert melee.screen().wins.count == 0


def test_a_match_without_a_winner_counts_nothing(tmp_path: Path) -> None:
    profile = player_folder(tmp_path / "player")
    melee = table(tmp_path, profile.folder)
    _ = melee.screen()
    _ = melee.play()
    game_writes(profile, mark_in(profile), 1, 1, 2, 30, 0, 0)
    _ = melee.match()
    game_writes(profile, mark_in(profile), 1, 1, 2, 40, 0, 0)
    assert melee.match().state == "playing"
    game_writes(profile, mark_in(profile), 0, 0, 1, 600, 1, 1)
    assert melee.match().state == "void"
    assert not saved(tmp_path).purse
    assert melee.screen().board


@pytest.mark.parametrize(
    "found",
    [
        battle(enemies=2),
        replace(battle(), enemies=(Enemy("Goths"),)),
        replace(battle(), enemies=(Enemy("Franks", (curse(),)),)),
        replace(battle(), side=Side.ALLY, ally="Goths", enemies=(Enemy("Franks"),)),
    ],
    ids=["two enemies", "another enemy", "a curse", "an ally"],
)
def test_the_game_is_refused_what_cannot_be_written(found: Rolled) -> None:
    with pytest.raises(gate.CannotPlayError):
        _ = gate.battle_for(found, 1)


def test_what_the_game_gets_has_the_mark_of_the_load() -> None:
    found = roll(FRANKS, DUELS, Setup(next(plain_seeds()), "hard"))
    given = gate.battle_for(found, 77)
    assert (given.mark, given.seed) == (77, found.seed)


def test_a_refused_battle_is_not_taken_into_the_game(tmp_path: Path) -> None:
    melee = table(tmp_path, player_folder(tmp_path / "player").folder, pool=GOTHS)
    _ = melee.screen()
    assert melee.play().state == "refused"
    assert melee.match().state == "none"
    assert saved(tmp_path).playing is None


def test_a_scenario_that_cannot_be_written_is_said(tmp_path: Path) -> None:
    melee = table(tmp_path, tmp_path / "no player")
    _ = melee.screen()
    said = melee.play()
    assert said.state == "refused"
    assert said.lines[0]
    assert saved(tmp_path).playing is None


def test_the_difficulty_and_the_battle_before(tmp_path: Path) -> None:
    melee = table(tmp_path)
    first = melee.screen()
    assert first.board
    assert not first.can_bring_back
    hard = melee.difficulty(3)
    assert hard.board
    assert (hard.difficulty, hard.board.number) == (3, first.board.number)
    assert melee.difficulty(99).difficulty == 3
    second = melee.roll()
    assert (second.difficulty, second.can_bring_back) == (3, True)
    back = melee.back()
    assert back.board
    assert back.board.number == first.board.number


def test_without_an_enemy_nothing_is_rolled_and_the_screen_says_why(tmp_path: Path) -> None:
    melee = table(tmp_path, pool=Pool())
    shown = melee.screen()
    assert shown.board is None
    assert shown.empty
    assert melee.play().state == "none"


def test_a_save_that_cannot_be_written_is_told(tmp_path: Path) -> None:
    _ = (tmp_path / "file").write_text("in the way", encoding="utf-8")
    assert table(tmp_path / "file" / "inside").screen().notice


def test_a_damaged_save_is_told_and_kept_aside(tmp_path: Path) -> None:
    _ = (tmp_path / "save.json").write_text("{", encoding="utf-8")
    assert table(tmp_path).screen().notice
    assert len(list(tmp_path.glob("save.json*"))) == 2


@pytest.mark.parametrize(
    ("outcome", "state", "paid"),
    [("won", "won", True), ("lost", "lost", True), ("gave up", "lost", False), ("no result", "void", False)],
)
def test_made_up_results_of_sample_data(tmp_path: Path, outcome: Pretended, state: str, paid: bool) -> None:
    melee = start.melee(None, tmp_path, POOL_FILE)
    assert melee.screen().sample
    assert melee.pretend("won").state == "none"
    assert melee.play().state == "waiting"
    assert melee.match().state == "waiting"
    end = melee.pretend(outcome)
    assert (end.state, bool(end.paid)) == (state, paid)
    assert not (tmp_path / start.SAVE).exists()  # nothing made up reaches the real save


def test_the_shipped_pool_never_takes_a_made_up_result(tmp_path: Path) -> None:
    assert start.melee(None, tmp_path).pretend("won").state == "none"


def test_each_modifier_on_the_table_says_what_it_does() -> None:
    cards = Cards(LIVE, PRICES, measured=True)
    said: set[str] = set()
    shares: list[float] = []
    for seed in range(60):
        board = cards.board(roll(LIVE, PRICES, Setup(seed, "hard", potential=2)))
        shares.append(board.reward.share)
        cursed = [each for seat in board.seats for each in seat.curses]
        said |= {each.text for each in (*board.globals, *board.boons, *cursed)}
    assert all(said)
    assert len(said) > 8
    assert all(0 < share <= 1 for share in shares)


def test_the_map_has_a_place_for_each_player() -> None:
    sides = {Side.ALONE: (1, 2, 2), Side.APART: (1, 2, 3)}
    for side, teams in sides.items():
        assert field_map.spec(battle(enemies=2, side=side)).teams == teams
    ally = replace(battle(enemies=2, side=Side.ALLY), ally="Goths")
    assert field_map.spec(ally).teams == (1, 1, 2, 2)


def test_a_seed_without_a_good_map_is_not_offered(monkeypatch: pytest.MonkeyPatch) -> None:
    def make(spec: maps.Spec) -> None:
        if spec.seed == 1:
            raise maps.NoMapError("no room")

    monkeypatch.setattr("crucible.screen.ahead.make", make)
    seeds = count(1)
    ahead = Ahead(FRANKS, DUELS, draw=lambda: next(seeds))
    assert ahead.take(0) == 2


def test_the_types_of_the_screen_are_made_from_the_values() -> None:
    assert typescript.TARGET.read_text(encoding="utf-8") == typescript.render()


def test_the_types_can_be_written(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = tmp_path / "values.ts"
    monkeypatch.setattr(typescript, "TARGET", target)
    assert typescript.main() == 0
    assert target.read_text(encoding="utf-8") == typescript.render()


def test_a_write_that_fails_is_told_until_one_works(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    melee = table(tmp_path)

    def full(*_: object) -> None:
        raise OSError("disk full")

    with monkeypatch.context() as broken:
        broken.setattr(save_file, "write", full)
        assert melee.screen().notice
    assert not melee.roll().notice


def running(tmp_path: Path):
    """A battle that the game has started, and reports."""
    profile = player_folder(tmp_path / "player")
    melee = table(tmp_path, profile.folder)
    _ = melee.screen()
    _ = melee.play()
    mark = mark_in(profile)
    game_writes(profile, mark, 1, 1, 2, 30, 0, 0)
    return profile, melee, mark


def test_a_running_battle_is_not_replaced_by_playing_another(tmp_path: Path) -> None:
    profile, melee, mark = running(tmp_path)
    _ = melee.match()
    _ = melee.roll()
    assert melee.play().state == "playing"
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    assert melee.match().state == "won"


def test_a_win_that_lands_just_before_play_is_shown_and_nothing_is_started(tmp_path: Path) -> None:
    profile, melee, mark = running(tmp_path)
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    assert melee.play().state == "won"
    assert saved(tmp_path).playing is None
    assert melee.play().state == "won"  # until the player has seen it


def test_a_battle_that_was_won_while_the_app_was_closed_is_paid_at_the_next_start(tmp_path: Path) -> None:
    profile, _, mark = running(tmp_path)
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    again = table(tmp_path, profile.folder)
    assert again.match().state == "won"
    assert saved(tmp_path).won == 1


def test_a_battle_without_a_report_is_still_waited_for_after_a_new_start(tmp_path: Path) -> None:
    profile, _, mark = running(tmp_path)
    _ = profile.report(SCENARIO).write_bytes(b"")
    again = table(tmp_path, profile.folder)
    assert again.match().state == "waiting"
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    assert again.match().state == "won"


def test_the_packed_file_starts_from_a_temporary_folder_near_the_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        start, "__file__", str(Path(tmp_path.anchor) / "tmp" / "_MEI1" / "crucible" / "screen" / "s.py")
    )
    assert start.melee(None, tmp_path).screen()


def test_a_loss_in_the_game_is_said_to_be_unmeasured_and_not_promised(tmp_path: Path) -> None:
    profile, melee, mark = running(tmp_path)
    shown = melee.screen().board
    assert shown
    assert "measured" in shown.reward.loss
    game_writes(profile, mark, 0, 0, 2, 600, 1, 0)
    assert "measured" in " ".join(melee.match().lines)


def test_a_battle_given_up_is_not_waited_for_again(tmp_path: Path) -> None:
    profile, melee, mark = running(tmp_path)
    assert melee.drop().state == "none"
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    assert table(tmp_path, profile.folder).match().state == "none"
    assert not saved(tmp_path).purse


def test_without_a_folder_of_a_player_a_battle_is_still_waited_for(tmp_path: Path) -> None:
    _, _, _ = running(tmp_path)
    assert table(tmp_path, tmp_path / "gone").match().state == "waiting"
