"""Installs made-up mods into a made-up folder of a player. The build has its own tests."""

import json
from pathlib import Path

import pytest
from made_mods import BUILT, EGYPT, HITTITES, SOUND, build_writes, built_from, files_of, run, write

from ror_missions import install
from ror_missions.campaigns import Mission
from ror_missions.cursor import UnreadableError
from userfolder.marker import MARKER


def test_installs_the_finished_campaigns_and_replaces_ours_whole(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    local = profile / "mods" / "local"
    assert run(profile) == 0
    assert sorted(path.name for path in local.iterdir()) == [HITTITES, "Somebody else's"]
    assert (local / HITTITES / MARKER).is_file()
    assert HITTITES in capsys.readouterr().out
    build_writes(monkeypatch, "second")
    assert run(profile) == 0
    assert files_of(local / HITTITES) == sorted([MARKER, "second.txt"])
    ours = [f"local/{HITTITES}", f"local/{HITTITES}/{MARKER}", f"local/{HITTITES}/second.txt"]
    theirs = ["local/Somebody else's", "local/Somebody else's/info.json"]
    assert files_of(profile / "mods") == sorted(["local", *ours, *theirs])


def test_installs_an_unfinished_campaign_only_when_it_is_named(profile: Path) -> None:
    assert run(profile, "--only", "egypt") == 0
    local = profile / "mods" / "local"
    assert sorted(path.name for path in local.iterdir()) == [EGYPT, "Somebody else's"]


def test_leaves_a_mod_with_our_name_that_is_not_ours(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    theirs = profile / "mods" / "local" / HITTITES
    theirs.mkdir()
    _ = (theirs / "info.json").write_text("theirs", encoding="utf-8")
    assert run(profile) == 2
    assert files_of(theirs) == ["info.json"]
    assert HITTITES in capsys.readouterr().err
    assert run(profile, "--remove") == 0
    assert files_of(theirs) == ["info.json"]


def test_a_failed_build_leaves_the_old_mod(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(profile) == 0
    before = files_of(profile / "mods")

    def build(*_: object) -> Path:
        raise UnreadableError("a voice is broken")

    built_from(monkeypatch, "second")
    monkeypatch.setattr(install, "build", build)
    assert run(profile) == 2
    assert files_of(profile / "mods") == before
    assert "a voice is broken" in capsys.readouterr().err


def test_a_folder_that_windows_holds_stays_as_it_was(profile: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert run(profile) == 0
    before = files_of(profile / "mods")
    build_writes(monkeypatch, "second")
    rename = Path.rename

    def held(path: Path, target: Path) -> Path:
        if target.parent.name == "local" and (path / "second.txt").exists():
            raise PermissionError("in use")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", held)
    monkeypatch.setattr("ror_missions.swap.PAUSE", 0)
    assert run(profile) == 2
    assert files_of(profile / "mods") == before


def test_takes_ours_out_again(profile: Path) -> None:
    assert run(profile) == 0
    assert run(profile, "--only", "egypt") == 0
    assert run(profile, "--remove", "--only", "egypt") == 0
    local = profile / "mods" / "local"
    assert sorted(path.name for path in local.iterdir()) == [HITTITES, "Somebody else's"]
    assert run(profile, "--remove") == 0
    left = ["canticle-removed.json", "local", "local/Somebody else's", "local/Somebody else's/info.json"]
    assert files_of(profile / "mods") == left


@pytest.mark.parametrize("more", [["--dry-run"], ["--dry-run", "--remove"]])
def test_a_dry_run_changes_nothing(more: list[str], profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(profile) == 0
    before = files_of(profile)
    _ = capsys.readouterr()
    assert run(profile, *more) == 0
    assert files_of(profile) == before
    assert HITTITES in capsys.readouterr().out


@pytest.mark.parametrize("more", [[], ["--remove"]])
def test_refuses_while_the_game_runs(
    more: list[str], profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(install, "game_runs", lambda: True)
    before = files_of(profile)
    assert run(profile, *more) == 2
    assert files_of(profile) == before
    assert "Close" in capsys.readouterr().err


@pytest.mark.parametrize("on", [True, False])
def test_says_whether_the_mod_has_to_be_switched_on(
    on: bool, profile: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status = profile / "mods" / "mod-status.json"
    content = json.dumps({"Mods": [{"Path": f"local//{HITTITES}", "Enabled": on}], "Unsub": []})
    _ = status.write_text(content, encoding="utf-8")
    assert run(profile) == 0
    assert ("click Mods" in capsys.readouterr().out) is not on
    assert status.read_text(encoding="utf-8") == content


def _unpacked_by_hand(profile: Path, monkeypatch: pytest.MonkeyPatch, files: list[str]) -> Path:
    """A folder with our name and without the marker, as a zip leaves it, and a build of today."""

    def build(missions: tuple[Mission, ...], _game: Path, work: Path) -> Path:
        write(work / "mod" / missions[0].campaign, BUILT, "new")
        return work / "mod" / missions[0].campaign

    monkeypatch.setattr(install, "build", build)
    mod = profile / "mods" / "local" / HITTITES
    write(mod, files, "old")
    return mod


@pytest.mark.parametrize("files", [BUILT, ["info.json", SOUND.upper()]])
def test_takes_over_our_mod_that_was_unpacked_by_hand(
    files: list[str], profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mod = _unpacked_by_hand(profile, monkeypatch, files)
    assert run(profile) == 0
    assert (mod / MARKER).is_file()
    assert [(mod / name).read_text(encoding="utf-8") for name in BUILT] == ["new"] * len(BUILT)
    assert "MODES" not in [path.name for path in mod.iterdir()]  # Windows finds `modes` by this name too.
    assert sorted(path.name for path in (profile / "mods").iterdir()) == ["canticle-kept", "local"]


@pytest.mark.parametrize(
    ("files", "named"), [([*BUILT, "modes/my notes.txt"], "my notes.txt"), (["info.json"], HITTITES)]
)
def test_leaves_a_folder_that_is_not_plainly_ours(
    files: list[str],
    named: str,
    profile: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mod = _unpacked_by_hand(profile, monkeypatch, files)
    before = files_of(profile / "mods")
    assert run(profile) == 2
    assert files_of(profile / "mods") == before
    assert (mod / "info.json").read_text(encoding="utf-8") == "old"
    said = capsys.readouterr().err
    assert named in said
    assert "Rename" in said


def test_keeps_the_unpacked_folder_until_the_new_one_stands(profile: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    mod = _unpacked_by_hand(profile, monkeypatch, BUILT)
    rename = Path.rename

    def held(path: Path, target: Path) -> Path:
        if target == mod and (path / MARKER).exists():
            raise PermissionError("in use")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", held)
    monkeypatch.setattr("ror_missions.swap.PAUSE", 0)
    assert run(profile) == 2
    assert (mod / "info.json").read_text(encoding="utf-8") == "old"


def test_a_take_updates_an_unfinished_campaign_that_you_installed(
    profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert run(profile, "--only", "egypt") == 0
    build_writes(monkeypatch, "second")
    assert run(profile, "--after-take") == 0
    assert files_of(profile / "mods" / "local" / EGYPT) == sorted([MARKER, "second.txt"])
