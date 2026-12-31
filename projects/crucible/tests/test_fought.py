"""The battles of the past: each stays in the save, with its numbers by name."""

import json
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from melee_battles import PRICES
from test_melee_save import played

from crucible.melee import progress, save_file
from crucible.melee.fought import Swapped, Taken
from crucible.melee.save import Save
from crucible.report import Tally
from crucible.report_numbers import MINUTES
from crucible.saves import transfer

TALLIES = (Tally({"kills": 4, "relics": 0}, {"population": (3, None, 9)}), Tally({"team": 2}))


def fought(*, players: tuple[Tally, ...] = TALLIES) -> Save:
    save, result = played(Save())
    save = replace(save, playing_as=Taken("Goths", (Swapped("a", "b", "elite"),), "arabia"))
    result = replace(result, played="2027-01-02T10:00:00+00:00", report=7, length=1260, players=players)
    return progress.settle(save, result, PRICES)[0]


def test_a_battle_stays_with_all_it_had_and_the_next_one_joins_it(tmp_path: Path) -> None:
    first = fought()
    again, result = played(first, win=False)
    both, _ = progress.settle(again, result, PRICES)
    save_file.write(both, tmp_path / "save")
    read = save_file.read(tmp_path / "save").save
    assert read is not None
    assert read == both
    assert [each.won for each in read.battles] == [True, False]
    old = read.battles[0]
    assert (old.taken.civ, old.taken.map, old.length, old.report) == ("Goths", "arabia", 1260, 7)
    assert old.players == TALLIES
    assert old.paid
    assert read.battles[1].players == ()  # nothing was told, which is not a row of zeros


def test_a_number_that_was_added_later_leaves_an_old_battle_as_it_is(tmp_path: Path) -> None:
    save_file.write(fought(), tmp_path / "save")
    read = save_file.read(tmp_path / "save").save
    assert read is not None
    assert read.battles[0].players[1].numbers.get("kills") is None


def test_a_save_from_before_the_battles_were_kept_gets_in(tmp_path: Path) -> None:
    save_file.write(Save(won=2), tmp_path / "save")
    raw = cast("dict[str, object]", json.loads((tmp_path / "save").read_text()))
    del raw["battles"], raw["playing_as"]
    _ = (tmp_path / "save").write_text(json.dumps(raw))
    assert save_file.read(tmp_path / "save").save == Save(won=2)


def test_an_exported_save_takes_its_battles_along() -> None:
    save = fought()
    assert transfer.read(transfer.export(save)).battles == save.battles


@pytest.mark.parametrize(
    "players",
    [
        (Tally({"kills": 10**13}),),
        (Tally(course={"population": (1,) * (MINUTES + 1)}),),
        (Tally(),) * 9,
    ],
    ids=["a number beyond the limit", "a course too long", "too many players"],
)
def test_an_import_with_more_than_a_battle_can_hold_is_refused(players: tuple[Tally, ...]) -> None:
    with pytest.raises(transfer.RefusedError):
        _ = transfer.read(transfer.export(fought(players=players)))
