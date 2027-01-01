"""History: the battles of a save as rows, and the figures that they add up to."""

from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pytest
from melee_battles import POOL_FILE, battle

from crucible.melee.fought import Fought, Taken
from crucible.melee.model import Item
from crucible.melee.pay import Reward
from crucible.melee.save import Save
from crucible.report import Tally
from crucible.screen import start
from crucible.screen.history import history
from crucible.screen.values import Figure, History

NOW = datetime(2027, 1, 2, 18).astimezone()


def fought(  # noqa: PLR0913 what one battle of the past is made of
    enemies: int = 1,
    *,
    won: bool = True,
    defeated: tuple[bool, ...] = (),
    numbers: tuple[dict[str, int], ...] = (),
    length: int | None = None,
    played: str = "",
    paid: tuple[Reward, ...] = (),
) -> Fought:
    players = tuple(Tally(each) for each in numbers)
    taken = Taken("Britons", map="arabia")
    return Fought(battle(enemies), taken, won, played, defeated, paid, length=length, players=players)


def seen(*battles: Fought) -> History:
    return history(Save(battles=battles), NOW)


def figure(found: History, name: str) -> Figure:
    return next(each for group in found.statistics for each in group.figures if each.name == name)


def test_no_battle_gives_no_row_and_no_figure() -> None:
    found = seen()
    assert (found.battles, found.statistics) == ((), ())


def test_a_row_says_only_what_was_recorded() -> None:
    bare = seen(fought()).battles[0].about.split(" · ")
    full = seen(fought(length=2880, played=NOW.isoformat())).battles[0].about.split(" · ")
    assert full[:2] == bare
    assert full[2:] == ["48 min", "today"]


@pytest.mark.parametrize(
    ("played", "said"),
    [("2027-01-01T12:00:00", "yesterday"), ("2026-12-29T12:00:00", "29 Dec 2026"), ("no date", "Conquest")],
)
def test_a_day_is_said_as_it_is_near(played: str, said: str) -> None:
    assert seen(fought(played=played)).battles[0].about.endswith(said)


def test_nine_battles_stand_with_the_latest_first() -> None:
    found = seen(*(fought(length=60 * n, won=n != 9) for n in range(1, 10)))
    assert [row.about.split(" · ")[2] for row in found.battles] == [f"{n} min" for n in range(9, 0, -1)]
    assert found.won == "8 of 9 won"


def test_in_a_loss_only_the_enemies_who_fell_are_not_grey() -> None:
    row = seen(fought(3, won=False, defeated=(True, False, False))).battles[0]
    assert [mark.down for mark in row.marks] == [True, False, False]


def test_eight_players_give_seven_marks_and_all_fell_in_a_win() -> None:
    assert [mark.down for mark in seen(fought(7)).battles[0].marks] == [True] * 7


def test_a_row_adds_up_what_was_paid() -> None:
    item = Reward("item", 1, "Franks", item=Item(1, "moderate", 0, "stave", "rare"))
    paid = (Reward("glory", 30), Reward("glory", 10), Reward("shards", 6, "Franks"), item)
    row = seen(fought(paid=paid)).battles[0]
    assert (row.glory, row.shards) == (40, 6)
    assert row.items == "Yew Stave"


def test_a_number_the_game_did_not_give_is_left_out_and_not_shown_as_0() -> None:
    found = seen(fought())
    for name in ("Kills", "Time in battle", "Castle Age", "Enemy Kings fallen", "Gathered"):
        assert figure(found, name).value == ""
    assert figure(found, "Battles won").value == "1"


def test_the_figures_add_up_the_battles_that_recorded_them() -> None:
    enemy = {"most_kings": 1, "second_of_losing_every_king": 90}
    found = seen(
        fought(numbers=({"kills": 1200, "second_of_castle_age": 1000, "relics": 0}, enemy), length=3000),
        fought(numbers=({"kills": 34, "second_of_castle_age": 940},), length=1200),
        fought(),
    )
    assert figure(found, "Kills").value == "1,234"
    assert figure(found, "Castle Age").value == "15:40"
    assert figure(found, "Enemy Kings fallen").value == "1"
    assert figure(found, "Quickest win").value == "20 min"
    assert figure(found, "Longest battle").value == "50 min"
    assert figure(found, "Best streak").value == "3"


def test_the_menu_has_history_once_a_battle_is_finished_and_an_old_save_has_none(tmp_path: Path) -> None:
    desk = start.desk(None, tmp_path, POOL_FILE)
    assert desk.new_game().opened
    table = desk.table()
    assert not table.screen().fought
    _ = table.play()
    assert not table.screen().fought  # out, and not finished
    _ = table.pretend("won")
    assert table.screen().fought
    assert len(table.history().battles) == 1
    assert not history(Save(won=3, lost=1), NOW).battles  # a save from before the records


def against(*civs: str, won: bool = False) -> Fought:
    found = fought(len(civs), won=won)
    enemies = tuple(replace(each, civ=civ) for each, civ in zip(found.rolled.enemies, civs, strict=True))
    return replace(found, rolled=replace(found.rolled, enemies=enemies))


def test_map_explored_is_the_average_share_and_only_full_maps_count_as_uncovered() -> None:
    part = figure(seen(fought(numbers=({"explored": 60},))), "Map explored")
    assert (part.value, part.note.split()[0]) == ("60%", "0")
    both = figure(seen(fought(numbers=({"explored": 60},)), fought(numbers=({"explored": 100},))), "Map explored")
    assert (both.value, both.note.split()[0]) == ("80%", "1")


def test_a_nemesis_is_counted_once_in_a_battle() -> None:
    assert figure(seen(against("Franks", "Franks", "Franks")), "Nemesis").note.endswith("once")


def test_a_figure_that_is_known_to_be_none_says_so_and_an_unknown_one_does_not() -> None:
    lost = seen(fought(won=False, numbers=({"kills": 0},)))
    for name in ("Quickest win", "Most beaten at once", "Hardest win"):
        assert figure(lost, name).note == "none yet"
    assert figure(lost, "Castle Age").note == "not reached"
    assert figure(seen(fought()), "Nemesis").note == "none yet"
    unknown = seen(fought())
    assert (figure(unknown, "Castle Age").note, figure(unknown, "Quickest win").note) == ("", "")


def test_the_totals_are_those_of_the_save_and_say_how_many_battles_kept_their_numbers() -> None:
    kept = fought(numbers=({"kills": 1},))
    found = history(Save(won=4, lost=1, battles=(kept, fought())), NOW)
    assert found.won.startswith("4 of 5")
    assert found.kept.startswith("1 ")
    assert (figure(found, "Battles won").value, figure(found, "Battles won").note) == ("4", "of 5 played")
    assert history(Save(won=1, battles=(kept,)), NOW).kept == ""


def test_one_battle_is_not_said_as_many() -> None:
    assert figure(seen(fought()), "Favourite").note == "1 battle"


def test_hours_have_a_decimal_and_no_time_is_no_minute() -> None:
    assert figure(seen(fought(length=5400)), "Time in battle").value == "1.5 h"
    found = seen(fought(length=0))
    assert figure(found, "Quickest win").value == "0 min"
    assert "0 min" in found.battles[0].about


def test_a_quickest_win_over_many_says_how_many() -> None:
    assert "5" in figure(seen(fought(5, length=60)), "Quickest win").note
