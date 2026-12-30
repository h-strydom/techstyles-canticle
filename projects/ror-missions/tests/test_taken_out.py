"""What somebody took out stays out, until he installs it by hand."""

from pathlib import Path

import pytest
from made_mods import EGYPT, HITTITES, run


def _ours(profile: Path) -> list[str]:
    return sorted(path.name for path in (profile / "mods" / "local").iterdir() if path.name != "Somebody else's")


def test_git_take_does_not_bring_back_what_was_taken_out(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(profile) == 0
    assert run(profile, "--remove") == 0
    _ = capsys.readouterr()
    assert run(profile, "--after-take") == 0
    assert _ours(profile) == []
    said = [line for line in capsys.readouterr().out.splitlines() if HITTITES in line]
    assert len(said) == 1
    assert "canticle install" in said[0]


@pytest.mark.parametrize("by_hand", [[], ["--only", "hittites"]])
def test_an_install_by_hand_brings_it_back(by_hand: list[str], profile: Path) -> None:
    assert run(profile, "--remove") == 0
    assert run(profile, *by_hand) == 0
    assert run(profile, "--after-take") == 0
    assert _ours(profile) == [HITTITES]


def test_only_the_named_campaign_stays_out(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(profile, "--remove", "--only", "egypt") == 0
    _ = capsys.readouterr()
    assert run(profile, "--after-take") == 0
    assert _ours(profile) == [HITTITES]
    assert EGYPT not in capsys.readouterr().out  # It is not finished, so nothing would have brought it.
    assert run(profile, "--remove", "--only", "hittites") == 0
    assert run(profile, "--only", "egypt") == 0
    assert run(profile, "--after-take") == 0
    assert _ours(profile) == [EGYPT]


def test_a_dry_run_remembers_nothing(profile: Path) -> None:
    assert run(profile, "--remove", "--dry-run") == 0
    assert run(profile, "--after-take") == 0
    assert _ours(profile) == [HITTITES]
