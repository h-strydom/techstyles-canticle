"""Reaches a real game: a Linux desktop with xdotool and ImageMagick, through commands that a local file names.

The local file is not in git, because it holds paths and names of one computer. The README describes it.
"""

import io
import json
import shlex
import subprocess
import time
from collections.abc import Sequence
from pathlib import Path
from typing import TypedDict, cast

from PIL import Image, UnidentifiedImageError

from matches.game import GameGoneError, NoWindowError, Status

_LOOK_SECONDS = 2
_ANSWER_SECONDS = 2  # after this the desktop may be frozen, so look
_COMMAND_SECONDS = 30
_START_SECONDS = 600
_NO_WINDOW = 3
_VERSION_MARK = bytes.fromhex("bd04effe")  # where a Windows program holds its version as numbers


class SettingsError(Exception):
    """The local file with the settings is missing or incomplete."""


class Settings(TypedDict):
    """The local file. A command is a list of words, so that no shell reads it."""

    run: list[str]  # gets a script for bash as one more word, and runs it on the desktop
    status: list[str]  # prints running, or paused while the computer is frozen
    start: list[str]
    stop: list[str]
    window: str  # the beginning of the window's title
    user_folder: str  # these two as the script sees them
    program: str
    store: str  # on this computer: raw files and references


def read_settings(path: Path) -> Settings:
    """Read the local file.

    Raises:
        SettingsError: It is not there, or something is missing in it.
    """
    try:
        found = cast("dict[str, object]", json.loads(path.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as error:
        raise SettingsError(f"The settings of this computer cannot be read: {error}") from error
    for name, kind in cast("dict[str, object]", Settings.__annotations__).items():
        value = found.get(name)
        if not value or not isinstance(value, str if kind is str else list):
            raise SettingsError(f'"{name}" is missing or wrong in {path}.')
    return cast("Settings", cast("object", found))


class Desktop:
    """One desktop with one game."""

    def __init__(self, settings: Settings) -> None:
        self._settings: Settings = settings
        self._frozen: float = 0.0

    @property
    def frozen_seconds(self) -> float:
        """How long the desktop stood still in total."""
        return self._frozen

    def status(self) -> Status:
        """Ask the command `status`."""
        answer = subprocess.run(
            self._settings["status"], capture_output=True, text=True, check=False, timeout=_COMMAND_SECONDS
        )
        word = answer.stdout.strip()
        return {"running": Status.RUNNING, "paused": Status.FROZEN}.get(word, Status.OFF)

    def seconds(self) -> float:
        """Read the clock without the frozen time."""
        return time.monotonic() - self._frozen

    def _wait_while_frozen(self) -> None:
        since = time.monotonic()
        frozen = False
        while self.status() is Status.FROZEN:
            frozen = True
            time.sleep(_LOOK_SECONDS)
        if frozen:
            self._frozen += time.monotonic() - since

    def wait(self, seconds: float) -> None:
        """Let time pass, and then wait until the desktop is not frozen."""
        time.sleep(seconds)
        self._wait_while_frozen()

    def _run(self, script: str, content: bytes = b"") -> subprocess.CompletedProcess[bytes]:
        """Run a script. It is never sent twice, unless the desktop was frozen and refused it."""
        while True:
            self._wait_while_frozen()
            command = [*self._settings["run"], script]
            with subprocess.Popen(
                command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
            ) as process:
                out, errors = self._talk(process, content)
            if process.returncode == 0 or self.status() is not Status.FROZEN:
                return subprocess.CompletedProcess(command, process.returncode, out, errors)

    def _talk(self, process: subprocess.Popen[bytes], content: bytes) -> tuple[bytes, bytes]:
        until = self.seconds() + _COMMAND_SECONDS
        while True:
            try:
                return process.communicate(content, timeout=_ANSWER_SECONDS)
            except subprocess.TimeoutExpired as slow:
                self._wait_while_frozen()
                if self.seconds() > until:
                    process.kill()
                    raise GameGoneError("The desktop does not answer.") from slow

    def _must(self, script: str, content: bytes = b"") -> bytes:
        done = self._run(script, content)
        if done.returncode != 0:
            raise GameGoneError(f"The desktop refused a command: {done.stderr.decode(errors='replace').strip()[:200]}")
        return done.stdout

    def picture(self) -> Image.Image:
        """Take a picture of the window."""
        title = shlex.quote(f"^{self._settings['window']}")
        done = self._run(
            f"w=$(xdotool search --onlyvisible --name {title} | tail -1); "
            + f'[ -n "$w" ] || exit {_NO_WINDOW}; import -window "$w" -depth 8 ppm:-'
        )
        if done.returncode != 0:
            raise NoWindowError("The game has no window.")
        try:
            with Image.open(io.BytesIO(done.stdout)) as picture:
                return picture.convert("RGB")
        except UnidentifiedImageError as error:
            raise GameGoneError("The game gave no picture.") from error

    def click(self, x: int, y: int) -> None:
        """Click, and put the pointer on an empty place. The game needs to see the pointer arrive."""
        _ = self._must(
            f"xdotool mousemove {x - 5} {y}; sleep 0.15; xdotool mousemove {x} {y}; sleep 0.25; "
            + "xdotool mousedown 1; sleep 0.1; xdotool mouseup 1; sleep 0.1; xdotool mousemove 960 150"
        )

    def key(self, name: str) -> None:
        """Press one key."""
        _ = self._must(f"xdotool key {shlex.quote(name)}")

    def write(self, text: str) -> None:
        """Type a text."""
        _ = self._must(f"xdotool type --delay 60 {shlex.quote(text)}")

    def _path(self, path: str) -> str:
        return shlex.quote(f"{self._settings['user_folder']}/{path}")

    def names(self, folder: str) -> list[str]:
        """List the files in a folder."""
        return self._must(f"ls -1 {self._path(folder)}").decode().splitlines()

    def get(self, path: str) -> bytes | None:
        """Read a file."""
        place = self._path(path)
        done = self._run(f"[ -e {place} ] || exit {_NO_WINDOW}; cat {place}")
        if done.returncode == _NO_WINDOW:
            return None
        if done.returncode != 0:
            raise GameGoneError("The desktop could not read a file.")
        return done.stdout

    def put(self, path: str, content: bytes) -> None:
        """Write a file."""
        place = self._path(path)
        _ = self._must(f'mkdir -p "$(dirname {place})" && cat > {place}', content)

    def remove(self, path: str) -> None:
        """Remove a file."""
        _ = self._must(f"rm -f {self._path(path)}")

    def build(self) -> str:
        """Read the version from the program's file, without the last number when it is 0."""
        program = shlex.quote(self._settings["program"])
        found = self._must(f"LC_ALL=C grep -aobUP '\\xbd\\x04\\xef\\xfe' {program} | head -1 | cut -d: -f1").strip()
        if not found.isdigit():
            raise GameGoneError("The program of the game holds no version.")
        mark = self._must(f"tail -c +{int(found) + 1} {program} | head -c 16")
        if not mark.startswith(_VERSION_MARK):
            raise GameGoneError("The version of the game could not be read.")
        parts = [int.from_bytes(mark[at : at + 2], "little") for at in (10, 8, 14, 12)]
        return ".".join(str(part) for part in (parts if parts[3] else parts[:3]))

    def _control(self, command: Sequence[str]) -> None:
        done = subprocess.run(command, capture_output=True, text=True, check=False, timeout=_START_SECONDS)
        if done.returncode != 0:
            raise GameGoneError(f"The command {command[-1]} failed: {(done.stderr or done.stdout).strip()[-300:]}")

    def start(self) -> None:
        """Run the command `start`."""
        self._control(self._settings["start"])

    def stop(self) -> None:
        """Run the command `stop`."""
        self._control(self._settings["stop"])
