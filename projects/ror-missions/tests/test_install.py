"""Installs made-up mods into a made-up folder of a player. The build has its own tests."""

import json
from pathlib import Path

import pytest

from ror_missions import install
from ror_missions.campaigns import Mission
from ror_missions.command import main
from ror_missions.cursor import UnreadableError
from ror_missions.installed import MARKER

HITTITES, EGYPT = "Reign of the Hittites", "Ascent of Egypt"


@pytest.fixture
def profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(install, "game_runs", lambda: False)

    def as_named(named: Path) -> Path:
        return named

    def all_there(_campaign: str, _game: Path) -> None:
        pass

    monkeypatch.setattr(install, "find_game", as_named)
    monkeypatch.setattr(install, "check", all_there)
    _build_writes(monkeypatch, "first")
    folder = tmp_path / "111"
    (folder / "mods" / "local" / "Somebody else's").mkdir(parents=True)
    _ = (folder / "mods" / "local" / "Somebody else's" / "info.json").write_text("theirs", encoding="utf-8")
    return folder


def _build_writes(monkeypatch: pytest.MonkeyPatch, content: str) -> None:
    def build(missions: tuple[Mission, ...], _game: Path, work: Path) -> Path:
        mod = work / "mod" / missions[0].campaign
        mod.mkdir(parents=True)
        _ = (mod / f"{content}.txt").write_text(content, encoding="utf-8")
        return mod

    monkeypatch.setattr(install, "build", build)


def _run(profile: Path, *more: str) -> int:
    return main(["install", "--game", str(profile.parent), "--profile", str(profile), *more])


def _files(folder: Path) -> list[str]:
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*"))


def test_installs_the_finished_campaigns_and_replaces_ours_whole(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    local = profile / "mods" / "local"
    assert _run(profile) == 0
    assert sorted(path.name for path in local.iterdir()) == [HITTITES, "Somebody else's"]
    assert (local / HITTITES / MARKER).is_file()
    assert HITTITES in capsys.readouterr().out
    _build_writes(monkeypatch, "second")
    assert _run(profile) == 0
    assert _files(local / HITTITES) == sorted([MARKER, "second.txt"])
    ours = [f"local/{HITTITES}", f"local/{HITTITES}/{MARKER}", f"local/{HITTITES}/second.txt"]
    theirs = ["local/Somebody else's", "local/Somebody else's/info.json"]
    assert _files(profile / "mods") == sorted(["local", *ours, *theirs])


def test_installs_an_unfinished_campaign_only_when_it_is_named(profile: Path) -> None:
    assert _run(profile, "--only", "egypt") == 0
    local = profile / "mods" / "local"
    assert sorted(path.name for path in local.iterdir()) == [EGYPT, "Somebody else's"]


def test_replaces_ours_under_an_older_name(profile: Path) -> None:
    local = profile / "mods" / "local"
    assert _run(profile) == 0
    _ = (local / HITTITES).rename(local / "An older name")
    assert _run(profile) == 0
    assert sorted(path.name for path in local.iterdir()) == [HITTITES, "Somebody else's"]


def test_leaves_a_mod_with_our_name_that_is_not_ours(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    theirs = profile / "mods" / "local" / HITTITES
    theirs.mkdir()
    _ = (theirs / "info.json").write_text("theirs", encoding="utf-8")
    assert _run(profile) == 2
    assert _files(theirs) == ["info.json"]
    assert HITTITES in capsys.readouterr().err
    assert _run(profile, "--remove") == 0
    assert _files(theirs) == ["info.json"]


def test_a_failed_build_leaves_the_old_mod(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _run(profile) == 0
    before = _files(profile / "mods")

    def build(*_: object) -> Path:
        raise UnreadableError("a voice is broken")

    monkeypatch.setattr(install, "build", build)
    assert _run(profile) == 2
    assert _files(profile / "mods") == before
    assert "a voice is broken" in capsys.readouterr().err


def test_a_folder_that_windows_holds_stays_as_it_was(profile: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert _run(profile) == 0
    before = _files(profile / "mods")
    _build_writes(monkeypatch, "second")
    rename = Path.rename

    def held(path: Path, target: Path) -> Path:
        if target.parent.name == "local" and (path / "second.txt").exists():
            raise PermissionError("in use")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", held)
    monkeypatch.setattr("ror_missions.installed.PAUSE", 0)
    assert _run(profile) == 2
    assert _files(profile / "mods") == before


def test_takes_ours_out_again(profile: Path) -> None:
    assert _run(profile) == 0
    assert _run(profile, "--only", "egypt") == 0
    assert _run(profile, "--remove", "--only", "egypt") == 0
    local = profile / "mods" / "local"
    assert sorted(path.name for path in local.iterdir()) == [HITTITES, "Somebody else's"]
    assert _run(profile, "--remove") == 0
    assert _files(profile / "mods") == ["local", "local/Somebody else's", "local/Somebody else's/info.json"]


@pytest.mark.parametrize("more", [["--dry-run"], ["--dry-run", "--remove"]])
def test_a_dry_run_changes_nothing(more: list[str], profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _run(profile) == 0
    before = _files(profile)
    _ = capsys.readouterr()
    assert _run(profile, *more) == 0
    assert _files(profile) == before
    assert HITTITES in capsys.readouterr().out


@pytest.mark.parametrize("more", [[], ["--remove"]])
def test_refuses_while_the_game_runs(
    more: list[str], profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(install, "game_runs", lambda: True)
    before = _files(profile)
    assert _run(profile, *more) == 2
    assert _files(profile) == before
    assert "Close" in capsys.readouterr().err


@pytest.mark.parametrize("on", [True, False])
def test_says_whether_the_mod_has_to_be_switched_on(
    on: bool, profile: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status = profile / "mods" / "mod-status.json"
    content = json.dumps({"Mods": [{"Path": f"local//{HITTITES}", "Enabled": on}], "Unsub": []})
    _ = status.write_text(content, encoding="utf-8")
    assert _run(profile) == 0
    assert ("click Mods" in capsys.readouterr().out) is not on
    assert status.read_text(encoding="utf-8") == content


SOUND = "modes/drs/sounds/canticle_one.wem"
BUILT = ["info.json", SOUND, "modes/campaign/one.json"]


def _write(mod: Path, files: list[str], content: str) -> None:
    for name in files:
        (mod / name).parent.mkdir(parents=True, exist_ok=True)
        _ = (mod / name).write_text(content, encoding="utf-8")


def _unpacked_by_hand(profile: Path, monkeypatch: pytest.MonkeyPatch, files: list[str]) -> Path:
    """A folder with our name and without the marker, as a zip leaves it, and a build of today."""

    def build(missions: tuple[Mission, ...], _game: Path, work: Path) -> Path:
        _write(work / "mod" / missions[0].campaign, BUILT, "new")
        return work / "mod" / missions[0].campaign

    monkeypatch.setattr(install, "build", build)
    mod = profile / "mods" / "local" / HITTITES
    _write(mod, files, "old")
    return mod


@pytest.mark.parametrize("files", [BUILT, ["info.json", SOUND.upper()]])
def test_takes_over_our_mod_that_was_unpacked_by_hand(
    files: list[str], profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mod = _unpacked_by_hand(profile, monkeypatch, files)
    assert _run(profile) == 0
    assert (mod / MARKER).is_file()
    assert [(mod / name).read_text(encoding="utf-8") for name in BUILT] == ["new"] * len(BUILT)
    assert not (mod / "MODES").exists()
    assert sorted(path.name for path in (profile / "mods").iterdir()) == ["local"]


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
    before = _files(profile / "mods")
    assert _run(profile) == 2
    assert _files(profile / "mods") == before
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
    monkeypatch.setattr("ror_missions.installed.PAUSE", 0)
    assert _run(profile) == 2
    assert (mod / "info.json").read_text(encoding="utf-8") == "old"
