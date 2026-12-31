"""The Grand Melee as the screen asks for it, with a made-up report in the place of the game."""

from collections.abc import Iterator
from dataclasses import replace
from itertools import count
from pathlib import Path

import pytest
from melee_battles import LIVE, POOL_FILE, PRICES, battle
from test_session import game_writes, mark_in, player_folder

from crucible.feats.pay import earned
from crucible.goals import GOALS
from crucible.maps import make as maps
from crucible.maps.archetypes import ARABIA, GOLDEN_PIT
from crucible.melee import field_map, save_file
from crucible.melee.battle_of import CannotPlayError, battle_of
from crucible.melee.model import Chosen, Setup, Side
from crucible.melee.pool import Opponent, Pool
from crucible.melee.roll import roll
from crucible.melee.save import Save
from crucible.saves.shelf import Shelf
from crucible.screen import start, typescript
from crucible.screen.ahead import Ahead
from crucible.screen.board import Cards
from crucible.screen.corners import PICTURES, corners
from crucible.screen.melee import Melee
from crucible.screen.values import Match, Pretended
from crucible.session import SCENARIO, Session

FRANKS = Pool((Opponent("Franks"),))
DUELS = replace(PRICES, players={"2": 1}, globals={"0": 1}, boons={"0": 1}, curse_points=0)


def seeds() -> Iterator[int]:
    return count(1)


def table(folder: Path, profile: Path | None = None, pool: Pool = FRANKS) -> Melee:
    given = seeds()
    return Melee(Session(profile), pool, DUELS, folder / "save.json", draw=lambda: next(given))


def sample_table(folder: Path) -> Melee:
    desk = start.desk(None, folder, POOL_FILE)
    assert desk.new_game().opened
    return desk.table()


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
    assert bool(end.fallen) is won  # the enemy did not fall in the loss
    assert bool(end.paid) is won
    everything = [*(each.paid for each in end.fallen), *end.paid]
    feats = sum(each.pay.amount for each in earned(Save(), saved(tmp_path)) if each.pay.kind == "glory")
    assert purse.get("glory", 0) == feats + sum(each.amount for each in everything if each.kind == "glory")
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


def test_what_the_game_gets_has_the_mark_of_the_load() -> None:
    found = roll(FRANKS, DUELS, Setup(1, "hard"))
    given = battle_of(found, FRANKS, 77)
    assert (given.mark, given.seed) == (77, found.seed)


def test_a_refused_battle_is_not_taken_into_the_game(tmp_path: Path) -> None:
    melee = table(tmp_path, player_folder(tmp_path / "player").folder)
    _ = melee.screen()
    held = saved(tmp_path)
    assert held.current
    gone = replace(held.current, boons=(Chosen("gone", "Gone", 1, 10),))
    save_file.write(replace(held, current=gone), tmp_path / "save.json")
    again = table(tmp_path, tmp_path / "player")
    assert again.play().state == "refused"
    assert again.match().state == "none"
    assert saved(tmp_path).playing is None
    with pytest.raises(CannotPlayError):
        _ = battle_of(gone, FRANKS, 1)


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
    melee = sample_table(tmp_path)
    assert melee.screen().sample
    assert melee.pretend("won").state == "none"
    assert melee.play().state == "waiting"
    assert melee.match().state == "waiting"
    end = melee.pretend(outcome)
    assert (end.state, bool(end.fallen)) == (state, paid)
    assert not Shelf(tmp_path).names()  # nothing made up reaches the real saves


def test_the_shipped_pool_never_takes_a_made_up_result(tmp_path: Path) -> None:
    desk = start.desk(None, tmp_path)
    assert desk.new_game().opened
    assert desk.table().pretend("won").state == "none"


def test_each_modifier_on_the_table_says_what_it_does() -> None:
    cards = Cards(LIVE, PRICES)
    said: set[str] = set()
    for seed in range(60):
        board = cards.board(roll(LIVE, PRICES, Setup(seed, "hard", potential=2)))
        assert [corner.title for corner in board.corners] == ["Goal", "Layout", "Resources", "Landmark"]
        assert {share.kind for share in board.reward.shares} == {"glory", "shard", "item"}
        cursed = [each for seat in board.seats for each in seat.curses]
        said |= {each.text for each in (*board.globals, *board.boons, *cursed)}
    assert all(said)
    assert len(said) > 8


def test_the_item_tile_says_how_near_the_certain_item_is() -> None:
    cards = Cards(LIVE, PRICES)
    found = roll(LIVE, PRICES, Setup(1, "hard"))
    said = [{share.kind: share.tip for share in cards.board(found, dry).reward.shares} for dry in (0, 2, 3)]
    assert len({tips["item"] for tips in said}) == len(said)
    assert not any(tips["glory"] or tips["shard"] for tips in said)


def test_a_corner_shows_what_the_roll_has_and_stays_quiet_otherwise() -> None:
    found = corners(GOALS["king"], GOLDEN_PIT.dials, {"start": "stone", "mines": "rich", "food": "hunting"})
    goal, layout, resources, landmark = found
    assert (goal.name, goal.art) == ("Kill the King", "regicide")
    assert layout.art
    assert (len(resources.lines), bool(resources.more)) == (2, True)
    assert landmark.art  # the middle of Golden Pit is always something
    quiet = corners(GOALS["conquer"], ARABIA.dials, {})[1:]
    assert [(corner.art, corner.more) for corner in quiet] == [("", "")] * 3
    assert all(corner.name for corner in quiet)


def test_every_picture_that_a_corner_names_is_in_the_repository() -> None:
    art = Path(__file__).parents[3] / "borrowed" / "game-art"
    named = {*PICTURES.values(), *(goal.art for goal in GOALS.values())}
    assert not [name for name in named if not [*art.glob(f"signs/{name}.webp"), *art.glob(f"modes/{name}.webp")]]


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
    desk = start.desk(None, tmp_path)
    assert desk.new_game().opened
    assert desk.table().screen()


def test_a_lost_battle_pays_what_the_fallen_enemy_pays_and_names_him(tmp_path: Path) -> None:
    profile, melee, mark = running(tmp_path)
    game_writes(profile, mark, 0, 0, 2, 600, 1, 1)
    end = melee.match()
    assert end.state == "lost"
    assert [(each.civ, each.art) for each in end.fallen] == [("Franks", "franks")]
    assert not end.paid  # nothing comes on top of a loss
    held = saved(tmp_path)
    assert sum(held.purse.values()) + len(held.items) > 0


def test_a_battle_can_be_played_once_more_and_is_drawn_for_anew(tmp_path: Path) -> None:
    profile, melee, mark = running(tmp_path)
    fought = saved(tmp_path).playing
    assert fought
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    end = melee.match()
    assert [(each.civ, each.art) for each in end.fallen] == [("Franks", "franks")]
    assert len(end.paid) == 2

    melee.put_back()

    again = saved(tmp_path).current
    assert again
    assert (again.seed, again.enemies, again.difficulty) == (fought.seed, fought.enemies, fought.difficulty)
    assert again.number != fought.number
    assert melee.play().state == "waiting"
    melee.put_back()  # without a result there is nothing to put back
    assert saved(tmp_path).current == again


def test_a_battle_given_up_is_not_waited_for_again(tmp_path: Path) -> None:
    profile, melee, mark = running(tmp_path)
    assert melee.drop().state == "none"
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    assert table(tmp_path, profile.folder).match().state == "none"
    assert not saved(tmp_path).purse


def test_without_a_folder_of_a_player_a_battle_is_still_waited_for(tmp_path: Path) -> None:
    _, _, _ = running(tmp_path)
    assert table(tmp_path, tmp_path / "gone").match().state == "waiting"
