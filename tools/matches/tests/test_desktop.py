import io
import json
import struct
import sys
from pathlib import Path

import pytest
from PIL import Image

from matches import desktop
from matches.desktop import Desktop, Settings, SettingsError, read_settings
from matches.game import GameGoneError, OtherWindowError, Status, UnreachableError

BOX = Path(__file__).with_name("invented_box.py")


def version(first: int, second: int, third: int, fourth: int) -> bytes:
    return struct.pack("<2I4H", 0xFEEF04BD, 0, second, first, fourth, third)


@pytest.fixture
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    monkeypatch.setattr(desktop, "_LOOK_SECONDS", 0.05)
    # The invented status counts how often it is asked. So a slow computer must not lead to more questions.
    monkeypatch.setattr(desktop, "_ANSWER_SECONDS", 25)
    picture = io.BytesIO()
    Image.new("RGB", (4, 2), (1, 2, 3)).save(picture, "PPM")
    _ = (tmp_path / "picture").write_bytes(picture.getvalue())
    _ = (tmp_path / "status").write_text("running")
    _ = (tmp_path / "program").write_bytes(b"MZ" * 9 + version(101, 103, 57257, 0))
    command = [sys.executable, str(BOX), str(tmp_path)]
    return Settings(
        run=[*command, "run"],
        status=[*command, "status"],
        start=[*command, "start"],
        stop=[*command, "stop"],
        window="A game",
        user_folder="user",
        program="program",
        store=str(tmp_path),
    )


def scripts(folder: Path) -> str:
    return (folder / "scripts.txt").read_text(encoding="utf-8")


def test_the_picture_and_the_input(settings: Settings, tmp_path: Path):
    box = Desktop(settings)
    assert box.picture().getpixel((0, 0)) == (1, 2, 3)
    box.click(30, 40)
    box.key("j")
    box.write("two words")
    sent = scripts(tmp_path)
    assert "'^A game'" in sent
    assert "mousemove 30 40" in sent
    assert "key j" in sent
    assert "'two words'" in sent


def test_files_go_in_and_out(settings: Settings, tmp_path: Path):
    box = Desktop(settings)
    box.put("xs/a.xs", b"text\n")
    assert box.get("xs/a.xs") == b"text\n"
    box.remove("xs/a.xs")
    assert box.get("xs/a.xs") is None
    assert box.names("savegame") == ["one.aoe2record", "two words.aoe2record"]
    assert "user/savegame" in scripts(tmp_path)


def test_the_build_leaves_out_a_last_zero(settings: Settings, tmp_path: Path):
    box = Desktop(settings)
    assert box.build() == "101.103.57257"
    _ = (tmp_path / "program").write_bytes(b"MZ" + version(101, 103, 57257, 4))
    assert box.build() == "101.103.57257.4"
    _ = (tmp_path / "program").write_bytes(b"MZ")
    with pytest.raises(GameGoneError, match="version"):
        _ = box.build()


def test_no_window_and_no_picture(settings: Settings, tmp_path: Path):
    box = Desktop(settings)
    _ = (tmp_path / "picture").write_bytes(b"nothing")
    with pytest.raises(GameGoneError, match="no picture"):
        _ = box.picture()
    (tmp_path / "no window").touch()
    with pytest.raises(GameGoneError, match="no window"):
        _ = box.picture()


def test_a_refused_command_says_why(settings: Settings):
    with pytest.raises(GameGoneError, match="no such key"):
        Desktop(settings).key("refuse")


def test_a_command_that_never_ends(settings: Settings, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(desktop, "_ANSWER_SECONDS", 0.05)
    monkeypatch.setattr(desktop, "_COMMAND_SECONDS", 0.5)
    with pytest.raises(GameGoneError, match="does not answer"):
        Desktop(settings).key("slow")


def test_a_frozen_desktop_is_waited_for(settings: Settings, tmp_path: Path):
    box = Desktop(settings)
    _ = (tmp_path / "status").write_text("paused paused running")
    box.wait(0)
    assert box.frozen_seconds > 0.1
    _ = (tmp_path / "status").write_text("exited")
    assert box.status() is Status.OFF


def test_a_command_that_a_frozen_desktop_refused_is_sent_again(settings: Settings, tmp_path: Path):
    _ = (tmp_path / "status").write_text("running paused paused running running")
    with pytest.raises(GameGoneError):
        Desktop(settings).key("refuse")
    assert scripts(tmp_path).count("refuse") == 2


def test_start_and_stop(settings: Settings, tmp_path: Path):
    box = Desktop(settings)
    box.start()
    box.stop()
    assert (tmp_path / "start").exists()
    assert (tmp_path / "stop").exists()
    settings["start"][-1] = "fail"
    with pytest.raises(GameGoneError, match="it is night"):
        box.start()


def test_the_local_file(settings: Settings, tmp_path: Path):
    path = tmp_path / "matches.json"
    with pytest.raises(SettingsError, match="cannot be read"):
        _ = read_settings(path)
    _ = path.write_text(json.dumps(settings))
    assert read_settings(path) == settings
    _ = path.write_text(json.dumps({**settings, "run": "a text"}))
    with pytest.raises(SettingsError, match='"run"'):
        _ = read_settings(path)


@pytest.mark.parametrize("what", ["click", "key", "write"])
def test_nothing_goes_to_another_window(settings: Settings, tmp_path: Path, what: str):
    (tmp_path / "another window").touch()
    box = Desktop(settings)
    send = {"click": lambda: box.click(1, 2), "key": lambda: box.key("j"), "write": lambda: box.write("text")}[what]
    with pytest.raises(OtherWindowError):
        send()


def test_the_window_gets_the_keyboard_before_a_text(settings: Settings, tmp_path: Path):
    """The game can be the active window while a list of Steam has the keyboard. A text once went there."""
    (tmp_path / "keyboard elsewhere").touch()
    Desktop(settings).write("text")
    assert (tmp_path / "typed here").exists()
    assert not (tmp_path / "typed elsewhere").exists()


def test_commands_of_this_computer_that_do_not_work(settings: Settings, monkeypatch: pytest.MonkeyPatch):
    box = Desktop(settings)
    settings["run"] = ["no such command"]
    with pytest.raises(UnreachableError, match="does not start"):
        box.key("j")
    settings["status"] = ["no such command"]
    with pytest.raises(UnreachableError, match="does not start"):
        _ = box.status()
    monkeypatch.setattr(desktop, "_COMMAND_SECONDS", 0.5)
    settings["status"] = [sys.executable, "-c", "import time; time.sleep(20)"]
    with pytest.raises(UnreachableError, match="no answer"):
        _ = box.status()


def test_a_file_that_the_game_begins_again_is_read_a_moment_later(settings: Settings, tmp_path: Path):
    """The file is gone for a moment then, between the look for it and the reading. That is no lost game."""
    box = Desktop(settings)
    box.put("xs/a.xs", b"text\n")
    _ = (tmp_path / "busy").write_text("2")
    assert box.get("xs/a.xs") == b"text\n"
    _ = (tmp_path / "busy").write_text("50")
    with pytest.raises(GameGoneError, match="could not read"):
        _ = box.get("xs/a.xs")
