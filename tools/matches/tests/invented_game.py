"""An invented game for the tests. Its screens are our own drawings, and all numbers are made up."""

import random
import struct
from collections.abc import Callable
from dataclasses import dataclass, field

from PIL import Image, ImageDraw

from matches.game import GameGoneError, NoWindowError, Status
from matches.pictures import LAYOUT, References
from matches.plan import CIVILIZATIONS

SEED = 4242
BLACK = "black"
PAPER, INK = (216, 176, 144), (60, 20, 20)
AIS = ["a person", "AI", "AI (CD version)", "AI (HD version)", "Canticle"]
DIFFICULTIES = ["Easiest", "Standard", "Moderate", "Hard", "Hardest", "Extreme"]
LINE = 21


def head(kind: int, second: int, victor: int) -> bytes:
    return struct.pack("<4i", kind, second, second * 1000, victor)


def start_record(civilizations: tuple[int, int], difficulty: int, limit: int, version: int = 3, mark: int = 7) -> bytes:
    record = head(1001, 0, 0) + struct.pack("<6i", version, SEED, 2, 1, difficulty, limit)
    record += struct.pack("<i", mark) if version > 2 else b""
    for civilization, name in zip(civilizations, (b"First", b"Second"), strict=True):
        record += struct.pack("<3i", civilization, 1, len(name)) + name
    return record


def state_record(second: int, victor: int, *, over: bool = False) -> bytes:
    """The script writes every value at each tenth second and at the end."""
    player = struct.pack("<i10f", int(not over), *(float(second + number) for number in range(10)))
    if second % 10 and not over:
        return head(1002, second, victor) + player * 2
    return head(1005, second, victor) + player * 2 + struct.pack("<14f6i", *[1.5] * 14, *range(6)) * 2


def units_record(second: int, player: int) -> bytes:
    return head(1003, second, 1) + struct.pack("<6i", player, 83, 12, 4, 7, -1)


def recorded(milliseconds: int, loser: int | None, *, complete: bool = True, computer_orders: int = 0) -> bytes:
    header = b"text of a computer player"
    content = struct.pack("<2I", 8 + len(header), 0) + header + bytes(32) + struct.pack("<2I", 2, milliseconds)
    content += (struct.pack("<IIB", 1, 40, 10) + bytes(39 + 4)) * computer_orders
    if loser:
        content += struct.pack("<IIB", 1, 4, 11) + bytes([loser, 0, 0]) + bytes(4)
    return content + (struct.pack("<I", 6) + b"the end" if complete else b"")


@dataclass
class Course:
    """What happens in one match, in game seconds."""

    ends: int = 200
    winner: int = 1
    recorded_winner: int | None = 0  # 0 for the same one
    page_winner: int = 0
    stands_still: int | None = None  # from this second on
    shows: str | None = None  # the screen that comes then
    freezes: int | None = None
    silent: bool = False  # the script does not run at all
    restarts: bool = False  # the script of a test begins the file again in each second
    computer_orders: int = 0  # that the recording holds
    recording_ends: int | None = None  # its end is never written, and it holds only so many seconds
    file_ends: int | None = None  # the script writes nothing more from this second on


def _drawing(name: str, size: tuple[int, int]) -> Image.Image:
    """Return coloured squares that differ for each name."""
    chance = random.Random(name)
    small = Image.frombytes("RGB", (8, 4), chance.randbytes(96))
    return small.resize(size, Image.Resampling.NEAREST)  # pyright: ignore[reportUnknownMemberType] no type for it


@dataclass
class InventedGame:
    """Plays the courses one after the other, and keeps time itself."""

    courses: list[Course]
    screen: str = "menu"
    off: bool = False
    starts: int = 0
    refuses_presses: int = 0
    starts_as: list[str] = field(default_factory=list)  # the screen after each start, and the menu when it is empty
    files: dict[str, bytes] = field(default_factory=dict)
    clicks: list[str] = field(default_factory=list)
    choices: dict[str, str] = field(default_factory=lambda: {"ai-1": AIS[0], "ai-2": "AI", "difficulty": "Hard"})
    civilizations: dict[str, str] = field(default_factory=lambda: {"1": "Franks", "2": "Franks"})
    our_map: bool = False
    other_mark: int = 0  # another script plays than the one that was installed
    stuck: str | None = None  # this page stays whatever is clicked, until a restart
    other_settings: bool = False
    on_wait: Callable[[], None] = lambda: None
    offer_after: int | None = None  # after so many clicks something unknown comes up, just before the next one
    pictures: int = 0
    _open: str | None = None
    _typed: str = ""
    _place: str = "1"
    _clock: float = 0.0
    _frozen: float = 0.0
    _speed: int = 2
    _second: float = -1.0
    _course: Course | None = None
    _recording: str = ""
    crown: int = 1
    crown_at: int = 530

    @property
    def frozen_seconds(self) -> float:
        return self._frozen

    def status(self) -> Status:
        return Status.OFF if self.off else Status.RUNNING

    def seconds(self) -> float:
        return self._clock

    def wait(self, seconds: float) -> None:
        self._clock += seconds
        self._play(seconds)
        self.on_wait()
        self._offer()

    def _offer(self) -> None:
        if self.offer_after is not None and len(self.clicks) >= self.offer_after:
            self.screen = "an offer"

    # The match

    def _limit(self) -> int:
        script = self.files["resources/_common/xs/canticle-match.xs"].decode()
        return int(script.partition("const int cLimit = ")[2].partition(";")[0])

    def _mark(self) -> int:
        script = self.files["resources/_common/xs/canticle-match.xs"].decode()
        return int(script.partition("const int cMark = ")[2].partition(";")[0]) + self.other_mark

    def begin(self) -> None:
        self._course = self.courses.pop(0)
        self.screen, self._second, self._speed = "match", -1.0, 2
        numbers = (CIVILIZATIONS[self.civilizations["1"]], CIVILIZATIONS[self.civilizations["2"]])
        difficulty = 4 - DIFFICULTIES.index(self.choices["difficulty"])
        if not self._course.silent:
            self.files["profile/canticle-match.xsdat"] = start_record(
                numbers, difficulty, self._limit(), mark=self._mark()
            )
        self._recording = f"savegame/SP {self.starts}-{len(self.files)}.aoe2record"
        self.files[self._recording] = recorded(0, None, complete=False)

    def _play(self, seconds: float) -> None:
        course = self._course
        if course is None:
            return
        until = self._second + seconds * self._speed
        while self._second + 1 <= until:
            self._second += 1
            second = int(self._second)
            if second == course.freezes:
                self._frozen += 40
            if course.stands_still is not None and second >= course.stands_still:
                self.screen, self._course = course.shows or "match", None
                return
            if second >= min(course.ends, self._limit()):
                self._end(course, second)
                return
            # The other player leads, so that a leader is never taken for the winner.
            self._write(state_record(second, 3 - course.winner))
            if second % 60 == 0:
                self._write(units_record(second, 1) + units_record(second, 2))

    def _write(self, content: bytes) -> None:
        course = self._course
        if course and (course.silent or (course.file_ends is not None and self._second >= course.file_ends)):
            return
        before = self.files["profile/canticle-match.xsdat"]
        if course and course.restarts:
            before = before[: len(start_record((1, 1), 0, 0))]
        self.files["profile/canticle-match.xsdat"] = before + content

    def _end(self, course: Course, second: int) -> None:
        limit = second < course.ends
        self.crown = 1 if limit else course.page_winner or course.winner
        winner = course.winner if course.recorded_winner == 0 else course.recorded_winner
        if limit:
            self._write(state_record(second, 2) + head(1004, second, 2))
        self._write(state_record(second, 1 if limit else course.winner, over=True))
        self.files[self._recording] = recorded(
            second * 1000,
            None if limit or winner is None else 3 - winner,
            computer_orders=course.computer_orders,
        )
        if course.recording_ends is not None:
            self.files[self._recording] = recorded(
                course.recording_ends * 1000, None, complete=False, computer_orders=course.computer_orders
            )
        self.screen, self._course = "ended", None

    # The screen

    def _draw_lobby(self, picture: Image.Image) -> None:
        for name, about in LAYOUT["screens"].items():
            if "part_of" in about:
                different = (name == "our-map" and not self.our_map) or (
                    name == "standard-rules" and self.other_settings
                )
                left, top, right, bottom = about["box"]
                picture.paste(_drawing(f"{name}{different}", (right - left, bottom - top)), (left, top))
        pen = ImageDraw.Draw(picture)
        for name, box in LAYOUT["fields"].items():
            pen.text((box[0] + 5, box[1] + 5), self.choices[name], INK)
        if self._open:
            left, _top, right, bottom = LAYOUT["fields"][self._open]
            lines = self._lines()
            pen.rectangle((left, bottom, right, bottom + 10 + LINE * len(lines)), PAPER)
            for number, line in enumerate(lines):
                chosen = line == self.choices[self._open]
                pen.text((left + 5, bottom + 8 + LINE * number), line, (180, 30, 30) if chosen else INK)

    def _lines(self) -> list[str]:
        return DIFFICULTIES if self._open == "difficulty" else AIS

    def picture(self) -> Image.Image:
        if self.off or self.screen == "no window":
            raise NoWindowError("no window")
        self.pictures += 1
        picture = Image.new("RGB", (1920, 1080), "black" if self.screen == BLACK else PAPER)
        if self.screen == "lobby":
            self._draw_lobby(picture)
        if self.screen in LAYOUT["screens"]:
            left, top, right, bottom = LAYOUT["screens"][self.screen]["box"]
            picture.paste(_drawing(self.screen, (right - left, bottom - top)), (left, top))
            # Something always moves in the game, so no two pictures are equal.
            picture.putpixel((self.pictures % 1920, 1070), (255, 90, 0))
        if self.screen == "statistics":
            pen = ImageDraw.Draw(picture)
            left = self.crown_at
            pen.rectangle((left, 256 + 50 * self.crown, left + 25, 266 + 50 * self.crown), (230, 200, 60))
            # The loser can be the most valuable player, and has a red ribbon then.
            pen.rectangle((left, 406 - 50 * self.crown, left + 15, 416 - 50 * self.crown), (200, 30, 40))
        return picture

    def click(self, x: int, y: int) -> None:
        if self.screen == "lobby" and self._open:
            _left, _top, _right, bottom = LAYOUT["fields"][self._open]
            number = (y - bottom - 5) // LINE
            if self.refuses_presses:
                self.refuses_presses -= 1
            else:
                self.choices[self._open] = self._lines()[number]
            self.clicks.append(f"{self._open} in the list")
            self._open = None
            return
        allowed = {
            "menu": {"single-player": "single-player"},
            "single-player": {"skirmish": "lobby"},
            "lobby": dict.fromkeys(["ai-1", "ai-2", "difficulty"], "lobby")
            | dict.fromkeys(["civilization-1", "civilization-2"], "civilization")
            | {"location": "location", "start": "match"},
            "location": dict.fromkeys(["location-search", "location-first"], "location")
            | dict.fromkeys(["location-apply", "location-cancel"], "lobby"),
            "civilization": dict.fromkeys(["civilization-search", "civilization-first"], "civilization")
            | dict.fromkeys(["civilization-confirm", "civilization-cancel"], "lobby"),
            "ended": {"leave-map": "statistics"},
            "statistics": {"statistics-leave": "menu"},
        }.get(self.screen, {})
        button = next((name for name in allowed if LAYOUT["buttons"][name] == [x, y]), None)
        if button is None:
            raise AssertionError(f"A blind click at {x}, {y} on the screen {self.screen}.")
        self.clicks.append(button)
        if self.screen == self.stuck:
            return
        self.screen = allowed[button]
        self._after(button)

    def _after(self, button: str) -> None:
        if button in LAYOUT["fields"]:
            self._open = button
        elif button in ("civilization-1", "civilization-2"):
            self._place = button[-1]
        elif button == "civilization-confirm":
            self.civilizations[self._place] = self._typed
        elif button == "location-apply":
            self.our_map = self._typed == "canticle-match"
        elif button == "statistics-leave":
            self.choices["ai-1"] = AIS[0]
        elif button == "start":
            self.begin()

    def key(self, name: str) -> None:
        assert self.screen == "match"
        if self.refuses_presses:
            self.refuses_presses -= 1
        else:
            self._speed = min(self._speed * 2, 8) if name == "j" else self._speed // 2

    def write(self, text: str) -> None:
        assert self.screen in ("civilization", "location")
        self._typed = text
        self._offer()

    # Files

    def names(self, folder: str) -> list[str]:
        self._offer()
        inside = [path.removeprefix(f"{folder}/") for path in self.files if path.startswith(f"{folder}/")]
        return [path for path in inside if "/" not in path]

    def get(self, path: str) -> bytes | None:
        if self.off:
            raise GameGoneError("off")
        return self.files.get(path)

    def put(self, path: str, content: bytes) -> None:
        self.files[path] = content

    def remove(self, path: str) -> None:
        _ = self.files.pop(path, None)

    def build(self) -> str:
        return "101.0.1"

    def start(self) -> None:
        self.starts += 1
        self.stuck = None
        self.off, self._course = False, None
        self.screen = self.starts_as.pop(0) if self.starts_as else "menu"
        self.choices["ai-1"] = AIS[0]

    def stop(self) -> None:
        self.off = True


def learn_all(references: References) -> None:
    """Make every reference from the invented screens."""
    game = InventedGame([], our_map=True)
    for screen in LAYOUT["screens"]:
        game.screen = "lobby" if "part_of" in LAYOUT["screens"][screen] else screen
        _ = references.learn(screen, game.picture())
    game.screen = "lobby"
    for field_, texts in (("ai-1", AIS), ("difficulty", DIFFICULTIES)):
        for text in texts:
            game.choices[field_] = text
            _ = references.learn(f"{field_}={text}", game.picture())
