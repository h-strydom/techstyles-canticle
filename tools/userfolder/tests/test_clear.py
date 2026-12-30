"""Clears a made-up folder of a player, and puts it back."""

import json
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
    "mods/mod-status.json",
]
VALUES = (Record("PKEY:My:gold", 5), Record("PKEY:3kcam1:Lü (1):x", -2))
HEAD, TAIL = b"settings" + struct.pack("<Q", 123456), b"\xff\xff more settings"


def _nfp(records: tuple[Record, ...]) -> bytes:
    """Write Player.nfp by hand, as the game lays it out."""
    raw = HEAD + struct.pack("<I", len(records))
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
    assert _values(profile) == ()
    said = capsys.readouterr().out
    assert all(
        word in said for word in ("Mine.aoe2scenario", "My.aoe2campaign", "mods/local/Data", "3kcam1", "1_Theirs")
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
    assert (_values(profile) == ()) is (kind == "banks")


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
    assert set(_values(profile)) == {Record("PKEY:My:gold", 9), VALUES[1]}
    assert "My:gold" in capsys.readouterr().out
    (profile / SCENARIO).unlink()
    assert _run(profile, "--put-back") == 0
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


def test_an_emptied_bank_reads_again(profile: Path) -> None:
    assert _run(profile, "banks") == 0
    assert _values(profile) == ()
    assert _run(profile, "banks") == 0
    assert read((profile / "profile" / "Player.nfp").read_bytes()).tail == TAIL
