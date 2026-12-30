"""Clears a made-up folder of a player, and puts it back."""

import json
import shutil
import struct
import zlib
from pathlib import Path

import pytest

from userfolder import command
from userfolder.bank import BankError, Record, read
from userfolder.marker import MARKER
from userfolder.removed import taken_out

SCENARIO = "resources/_common/scenario/Mine.aoe2scenario"
ROR = "modes/Pompeii/resources/_common"
ROR_SCENARIO = f"{ROR}/scenario/deeper/Old.AOE2SCENARIO"
CAMPAIGN = f"{ROR}/campaign/My.aoe2campaign"
OURS = "mods/local/Reign of the Hittites"
DATA = "mods/local/Data"
TAKEN = [SCENARIO, ROR_SCENARIO, CAMPAIGN, f"{OURS}/{ROR}/campaign/H.aoe2campaign", f"{DATA}/{ROR}/dat/civ.json"]
STAYS = [
    "savegame/one.aoe2spgame",
    f"{ROR}/savegame/two.aoe2record",
    "profile/Hotkeys/Base.hkp",
    "profile/state.xsdat",
    "resources/_common/xs/a.xs",
    "resources/_common/random-map-scripts/a.rms",
    "resources/_common/ai/notes.txt",
    "mods/local/A UI mod/widgetui/a.png",
    "mods/subscribed/1_Theirs/resources/_common/dat/x.dat",
    "mods/subscribed/1_Theirs/resources/_common/campaign/Theirs Online.aoe2campaign",
    "mods/mod-status.json",
]
CUSTOM = Record("PKEY:My:gold", 5)  # My.aoe2campaign stands in the folder.
ONLINE = Record("PKEY:Theirs Online:wood", 1)  # A campaign of a subscribed mod.
OFFICIAL = Record("PKEY:3kcam1:Lü (1):x", -2)
GONE = Record("PKEY:Old Test:n", 3)  # No campaign of this name is anywhere.
VALUES = (CUSTOM, ONLINE, OFFICIAL, GONE)
HEAD, TAIL = b"settings" + struct.pack("<Q", 123456), b"\xff\xff more settings"


def _nfp(records: tuple[Record, ...], head: bytes = HEAD) -> bytes:
    """Write Player.nfp by hand, as the game lays it out."""
    raw = head + struct.pack("<I", len(records))
    for record in records:
        name = record.name.encode()
        raw += struct.pack("<Q", len(name)) + name + struct.pack("<q", record.value)
    packer = zlib.compressobj(1, zlib.DEFLATED, -15)
    return packer.compress(raw + TAIL) + packer.flush()


def _write(folder: Path, name: str, content: bytes = b"x") -> None:
    (folder / name).parent.mkdir(parents=True, exist_ok=True)
    _ = (folder / name).write_bytes(content)


def _files(folder: Path) -> dict[str, bytes]:
    found = (path for path in folder.rglob("*") if path.is_file() and "canticle-cleared" not in path.parts)
    return {path.relative_to(folder).as_posix(): path.read_bytes() for path in found}


@pytest.fixture
def profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "Age of Empires 2 DE" / "111"
    for name in (*TAKEN, *STAYS):
        _write(folder, name)
    _write(folder, f"{OURS}/{MARKER}", json.dumps({"campaign": "reign-of-the-hittites"}).encode())
    _write(folder, "profile/Player.nfp", _nfp(VALUES))
    monkeypatch.setattr(command, "game_runs", lambda: False)
    _answer(monkeypatch, "yes")
    return folder


def _answer(monkeypatch: pytest.MonkeyPatch, answer: str) -> None:
    def ask(_: str) -> str:
        return answer

    monkeypatch.setattr("builtins.input", ask)


def _run(profile: Path, *words: str) -> int:
    return command.main(["--profile", str(profile), *words])


def _values(profile: Path) -> tuple[Record, ...]:
    return read((profile / "profile" / "Player.nfp").read_bytes()).records


def test_takes_all_kinds_and_nothing_else_and_puts_them_back(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    before = _files(profile)
    assert _run(profile) == 0
    after = _files(profile)
    assert not set(TAKEN) & set(after)
    assert all(after[name] == before[name] for name in STAYS)
    assert _values(profile) == (OFFICIAL, GONE)
    said = capsys.readouterr().out
    assert all(
        word in said
        for word in ("Mine.aoe2scenario", "My.aoe2campaign", "mods/local/Data", "Theirs Online", "Old Test", "1_Theirs")
    )
    assert taken_out(profile / "mods") == {"reign-of-the-hittites"}

    assert _run(profile, "--put-back") == 0
    back = _files(profile)
    assert {name: back[name] for name in before if name != "profile/Player.nfp"} == {
        name: content for name, content in before.items() if name != "profile/Player.nfp"
    }
    assert set(_values(profile)) == set(VALUES)
    assert not taken_out(profile / "mods")


@pytest.mark.parametrize(
    ("kind", "gone"),
    [
        ("scenarios", [SCENARIO, ROR_SCENARIO]),
        ("campaigns", [CAMPAIGN, TAKEN[3]]),
        ("datamods", [TAKEN[4]]),
        ("banks", []),
    ],
)
def test_one_kind_alone(kind: str, gone: list[str], profile: Path) -> None:
    assert _run(profile, kind) == 0
    assert sorted(set(TAKEN) - set(_files(profile))) == sorted(gone)
    assert _values(profile) == ((OFFICIAL, GONE) if kind == "banks" else VALUES)


@pytest.mark.parametrize(("words", "answer"), [(["--dry-run"], "yes"), ([], ""), ([], "no")])
def test_changes_nothing_without_a_yes(
    words: list[str], answer: str, profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _answer(monkeypatch, answer)
    before = _files(profile)
    assert _run(profile, *words) == 0
    assert _files(profile) == before
    assert not (profile / "canticle-cleared").exists()


@pytest.mark.parametrize("words", [[], ["--put-back"]])
def test_refuses_while_the_game_runs(words: list[str], profile: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(command, "game_runs", lambda: True)
    before = _files(profile)
    assert _run(profile, *words) == 2
    assert _files(profile) == before


def test_put_back_writes_over_nothing(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _run(profile) == 0
    _write(profile, SCENARIO, b"new")
    _write(profile, "profile/Player.nfp", _nfp((Record("PKEY:My:gold", 9),)))
    assert _run(profile, "--put-back") == 0
    assert (profile / SCENARIO).read_bytes() == b"new"
    assert set(_values(profile)) == {Record("PKEY:My:gold", 9), ONLINE}
    assert "My:gold" in capsys.readouterr().out
    (profile / SCENARIO).unlink()
    assert _run(profile, "--put-back", _cleared(profile)[-1]) == 0
    assert (profile / SCENARIO).read_bytes() == b"x"


def test_put_back_brings_one_run_at_a_time(profile: Path) -> None:
    assert _run(profile, "scenarios") == 0
    assert _run(profile, "datamods") == 0
    assert _run(profile, "--put-back") == 0
    assert (profile / TAKEN[4]).is_file()
    assert not (profile / SCENARIO).exists()
    assert _run(profile, "--put-back") == 0
    assert (profile / SCENARIO).is_file()


@pytest.mark.parametrize("linked", ["resources/_common/scenario/out", "mods/local/Linked", f"{ROR}/campaign"])
def test_never_follows_a_link(linked: str, profile: Path, tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    _write(outside, "Theirs.aoe2scenario")
    _write(outside, "Theirs.aoe2campaign")
    link = profile / linked
    if link.exists():
        _ = link.rename(tmp_path / "moved away")
    try:
        link.symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Windows allows no link here")
    before = _files(outside)
    assert _run(profile) == 0
    assert _files(outside) == before
    assert link.is_symlink()


@pytest.mark.parametrize("content", [b"not packed", zlib.compress(b"PKEY:"), _nfp(VALUES)[:-3]])
def test_leaves_a_bank_of_another_form_alone(content: bytes, profile: Path) -> None:
    _write(profile, "profile/Player.nfp", content)
    with pytest.raises(BankError):
        _ = read(content)
    assert _run(profile) == 0
    assert (profile / "profile" / "Player.nfp").read_bytes() == content
    assert not (profile / SCENARIO).exists()


@pytest.mark.parametrize(
    ("words", "left"),
    [
        ([], (OFFICIAL, GONE)),
        (["--official"], (GONE,)),
        (["--unknown"], (OFFICIAL,)),
        (["--official", "--unknown"], ()),
    ],
)
def test_takes_only_custom_values_unless_told(words: list[str], left: tuple[Record, ...], profile: Path) -> None:
    assert _run(profile, "banks", *words) == 0
    assert _values(profile) == left
    assert _run(profile, "--put-back") == 0
    assert set(_values(profile)) == set(VALUES)


def test_says_in_one_line_each_what_it_leaves(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _run(profile, "banks", "--dry-run") == 0
    said = capsys.readouterr().out.splitlines()
    assert [line.split(":")[1].split()[0] for line in said if "--official" in line] == ["1"]
    assert ["Old Test" in line for line in said if "--unknown" in line] == [True]


@pytest.mark.parametrize("name", ["acam1", "coop3", "3kcam1"])
def test_a_mod_that_replaces_a_campaign_of_the_game_takes_no_choices(name: str, profile: Path) -> None:
    record = Record(f"PKEY:{name}:choice", 1)
    _write(profile, f"mods/local/Override/resources/_common/campaign/{name}.aoe2campaign")
    _write(profile, "profile/Player.nfp", _nfp((record,)))
    assert _run(profile, "banks") == 0
    assert _values(profile) == (record,)


def test_knows_a_campaign_that_was_cleared_before(profile: Path) -> None:
    assert _run(profile, "campaigns") == 0
    assert _run(profile, "banks") == 0
    assert _values(profile) == (OFFICIAL, GONE)


def test_an_emptied_bank_reads_again(profile: Path) -> None:
    assert _run(profile, "banks", "--official", "--unknown") == 0
    assert _values(profile) == ()
    assert _run(profile, "banks") == 0
    assert read((profile / "profile" / "Player.nfp").read_bytes()).tail == TAIL


def _cleared(profile: Path) -> list[str]:
    return sorted(folder.name for folder in (profile / "canticle-cleared").glob("*"))


def test_stops_when_the_bank_changed_while_the_question_waited(
    profile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    played = _nfp((*VALUES, Record("PKEY:My:new", 1)))

    def play_then_answer(_: str) -> str:
        _write(profile, "profile/Player.nfp", played)
        return "yes"

    monkeypatch.setattr("builtins.input", play_then_answer)
    before = _files(profile) | {"profile/Player.nfp": played}
    assert _run(profile) == 2
    assert _files(profile) == before
    assert not _cleared(profile)
    assert "Player.nfp" in capsys.readouterr().out


@pytest.mark.parametrize("now", [None, b"not packed"])
def test_put_back_never_brings_the_old_file_and_still_brings_the_rest(
    now: bytes | None, profile: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = profile / "profile" / "Player.nfp"
    assert _run(profile) == 0
    if now is None:
        file.unlink()
    else:
        _ = file.write_bytes(now)
    _ = capsys.readouterr()
    assert _run(profile, "--put-back") == 0
    assert (file.read_bytes() if file.exists() else None) == now
    assert (profile / SCENARIO).is_file()
    assert not taken_out(profile / "mods")
    assert "saved values" in capsys.readouterr().out


def test_a_run_with_something_in_the_way_does_not_hide_the_older_one(
    profile: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _run(profile, "scenarios") == 0
    assert _run(profile, "datamods") == 0
    newest = _cleared(profile)[-1]
    _write(profile, TAKEN[4], b"new")
    _ = capsys.readouterr()
    assert _run(profile, "--put-back") == 0
    assert f"uv run --package canticle canticle put-back {newest}" in capsys.readouterr().out
    assert _run(profile, "--put-back") == 0
    assert (profile / SCENARIO).is_file()
    shutil.rmtree(profile / DATA)
    assert _run(profile, "--put-back", newest) == 0
    assert (profile / TAKEN[4]).read_bytes() == b"x"


def test_a_file_that_is_held_does_not_stop_the_others(profile: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert _run(profile, "scenarios") == 0
    rename = Path.rename

    def held(path: Path, target: Path) -> Path:
        if path.name == "Mine.aoe2scenario":
            raise PermissionError("in use")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", held)
    assert _run(profile, "--put-back") == 0
    assert (profile / ROR_SCENARIO).is_file()


def test_the_printed_command_names_the_folder_that_was_asked_for(
    profile: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _run(profile) == 0
    said = capsys.readouterr().out.splitlines()
    assert [line for line in said if "canticle put-back" in line and f'--profile "{profile}"' in line]


def test_a_stop_half_way_keeps_git_take_from_installing_it_again(
    profile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    rename = Path.rename

    def held(path: Path, target: Path) -> Path:
        if path.name == "Data":
            raise PermissionError("in use")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", held)
    assert _run(profile) == 2
    assert taken_out(profile / "mods") == {"reign-of-the-hittites"}


def test_an_empty_bank_with_two_places_that_fit_is_refused(profile: Path) -> None:
    other = struct.pack("<Q", 123456) + struct.pack("<I", 0)
    with pytest.raises(BankError):
        _ = read(_nfp((), other + HEAD))
    content = _nfp(VALUES, other + HEAD)
    _write(profile, "profile/Player.nfp", content)
    assert _run(profile, "banks", "--official", "--unknown") == 0
    assert (profile / "profile" / "Player.nfp").read_bytes() == content
    assert not _cleared(profile)
