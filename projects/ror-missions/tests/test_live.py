"""A campaign that is published on the mod site: `git take` leaves it alone and says what to do."""

from pathlib import Path

import pytest
from made_mods import EGYPT, HITTITES, build_writes, files_of, run

from ror_missions import install
from ror_missions.installed import MARKER
from ror_missions.live import Live, live_campaigns
from ror_missions.news import new_lines

ADDRESS = "https://www.ageofempires.com/mods/details/616710/"
LIVE = Live("reign-of-the-hittites", 616710, HITTITES, ADDRESS)
SUBSCRIBED = "616710_Reign of the Hittites (AoE1 DE campaign for Return of Rome)"
REMOVE = ("--remove", "--only", HITTITES)


def _publish(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(install, "live_campaigns", lambda: [LIVE])


def _subscribe(profile: Path, folder: str = SUBSCRIBED) -> None:
    (profile / "mods" / "subscribed" / folder).mkdir(parents=True)


def _take(profile: Path, capsys: pytest.CaptureFixture[str]) -> list[str]:
    _ = capsys.readouterr()
    assert run(profile, "--after-take") == 0
    return capsys.readouterr().out.splitlines()


def test_the_list_has_the_published_campaign() -> None:
    assert LIVE in live_campaigns()


@pytest.mark.parametrize("subscribed", [False, True])
def test_a_take_keeps_the_local_copy_and_says_last_how_to_remove_it(
    subscribed: bool, profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(profile) == 0
    before = files_of(profile / "mods" / "local")
    _publish(monkeypatch)
    build_writes(monkeypatch, "second")
    if subscribed:
        _subscribe(profile)
    for _ in range(2):  # At every take, until the local copy is gone.
        said = _take(profile, capsys)
        assert files_of(profile / "mods" / "local") == before
        assert [HITTITES in line for line in said] == [False] * (len(said) - 1) + [True]
        assert f'--remove --only "{HITTITES}"' in said[-1]
        assert (ADDRESS in said[-1]) is not subscribed
        assert ("twice" in said[-1]) is subscribed


@pytest.mark.parametrize("folder", ["", "6167100_Something else", "616710"])
def test_without_a_copy_it_builds_nothing_and_gives_the_address(
    folder: str, profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _publish(monkeypatch)
    if folder:
        _subscribe(profile, folder)
    said = _take(profile, capsys)
    assert not (profile / "mods" / "local" / HITTITES).exists()
    assert [line for line in said if HITTITES in line] == [said[-1]]
    assert ADDRESS in said[-1]


def test_says_nothing_to_a_subscriber_without_a_copy(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _publish(monkeypatch)
    _subscribe(profile)
    assert not any(HITTITES in line for line in _take(profile, capsys))


@pytest.mark.parametrize("changed", [False, True])
def test_the_named_command_removes_it_for_good(
    changed: bool, profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(profile) == 0
    assert run(profile, "--only", "egypt") == 0
    _publish(monkeypatch)
    mod = profile / "mods" / "local" / HITTITES
    if changed:
        _ = (mod / "first.txt").write_text("edited", encoding="utf-8")
    assert run(profile, *REMOVE) == 0
    assert not mod.exists()
    assert (profile / "mods" / "local" / EGYPT).exists()
    assert (profile / "mods" / "canticle-kept").exists() is changed
    said = _take(profile, capsys)
    assert not mod.exists()
    assert not any("--remove" in line for line in said)


def test_a_folder_without_our_mark_is_to_be_deleted_by_hand(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _publish(monkeypatch)
    mod = profile / "mods" / "local" / HITTITES
    mod.mkdir()
    said = _take(profile, capsys)
    assert str(mod) in said[-1]
    assert "--remove" not in said[-1]


def test_a_take_that_cannot_install_still_reminds(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(profile) == 0
    _publish(monkeypatch)

    def broken(*_: object) -> None:
        raise OSError("disk")

    monkeypatch.setattr(install, "recover", broken)
    assert "--remove --only" in _take(profile, capsys)[-1]


@pytest.mark.parametrize("subscribed", [False, True])
def test_by_hand_it_installs_only_when_named_and_warns_of_two(
    subscribed: bool, profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _publish(monkeypatch)
    if subscribed:
        _subscribe(profile)
    mod = profile / "mods" / "local" / HITTITES
    assert run(profile) == 0
    assert not mod.exists()
    _ = capsys.readouterr()
    assert run(profile, "--only", "hittites") == 0
    assert (mod / MARKER).is_file()
    assert ("twice" in capsys.readouterr().out) is subscribed


def test_the_news_does_not_promise_it_for_the_online_mod() -> None:
    new = f"## Not published yet\n\n### {HITTITES}\n\n- Better.\n\n### All missions\n\n- Fish.\n"
    headings = [line for line in new_lines("", new) if line and not line.startswith("- ")]
    assert headings[0].startswith(HITTITES)
    assert headings[0] != HITTITES
    assert headings[1] == "All missions"
