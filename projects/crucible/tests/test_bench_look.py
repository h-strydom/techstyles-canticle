"""The match for a person holds every borrowed effect that no script can read."""

from pathlib import Path

from crucible.bench import look
from crucible.bench.__main__ import main
from crucible.bench.group import Refused, choose
from crucible.civs.load import load
from crucible.give.model import Change

CATALOGUE = load()


def test_every_borrowed_piece_is_read_by_the_bench_or_looked_at() -> None:
    borrowed = [
        key
        for key, piece in CATALOGUE.pieces.items()
        if any(effect.do == "as_game" for effect in piece.versions["normal"])
    ]
    unread = {key for key in borrowed if isinstance(choose(CATALOGUE, key, "normal"), Refused)}

    assert unread <= set(look.LOOKED) | set(look.UNSEEABLE)


def test_only_the_ally_gets_the_team_research() -> None:
    gifts = look.gifts(CATALOGUE)

    assert set(gifts) == {1, 2}
    assert {each.of for each in gifts[2] if isinstance(each, Change)} == {1}


def test_the_match_is_written(tmp_path: Path) -> None:
    assert main(["look", "--out", str(tmp_path)]) == 0

    assert (tmp_path / "canticle-bench-look.aoe2scenario").stat().st_size > 0
