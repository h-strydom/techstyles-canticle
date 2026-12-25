"""The program that goes between the two files. The states are invented."""

import struct
import subprocess
import sys
from pathlib import Path

import pytest

from orders import courier
from orders.command import main
from orders.courier import ORDERS, STATE, Courier, read_state

OBJECTS = 40


def state(mark: int = 77, turn: int = 5, order: int = 1, who: int = 3) -> bytes:
    """What orders.xs writes in one run, after the records that the runner of the matches needs."""
    numbers = [float(number) for index in range(OBJECTS) for number in (index, 1, 448, 30 + index, 40, 45, -1, 0)]
    head = struct.pack("<12i", 1, mark, 1, turn, 1, 60_000, 1, order, 1, who, 5, len(numbers))
    tail = struct.pack("<5i", 1, turn, 1, mark, 0)
    front = struct.pack("<4i", 1006, 60, 60_000, 1) + struct.pack("<i", 5) + b"state"
    return b"other records" + front + head + struct.pack(f"<{len(numbers)}f", *numbers) + tail


class Clock:
    """Time that only passes when somebody sleeps."""

    def __init__(self) -> None:
        self.now: float = 100.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


@pytest.fixture
def clock() -> Clock:
    return Clock()


def orders_in(folder: Path) -> tuple[int | float, ...]:
    return struct.unpack("<5i2f2i", (folder / ORDERS).read_bytes())


def test_the_answer_names_the_match_and_the_state(tmp_path: Path, clock: Clock):
    one = Courier(tmp_path, 0.05, clock, clock.sleep)
    _ = (tmp_path / STATE).write_bytes(state())
    assert one.look()
    assert orders_in(tmp_path) == (77, 5, 1, 3, 50, 36, 40, 5, 77)
    assert not list(tmp_path.glob("*.part"))


def test_it_thinks_as_long_as_it_should(tmp_path: Path, clock: Clock):
    one = Courier(tmp_path, 0.05, clock, clock.sleep)
    _ = (tmp_path / STATE).write_bytes(state())
    before = clock.now
    _ = one.look()
    assert round(clock.now - before, 6) == 0.05


def test_one_question_gets_one_answer(tmp_path: Path, clock: Clock):
    one = Courier(tmp_path, 0.05, clock, clock.sleep)
    for turn in (5, 5, 6, 7):
        _ = (tmp_path / STATE).write_bytes(state(turn=turn))
        _ = one.look()
    assert (one.states, one.orders) == (3, 1)
    _ = (tmp_path / STATE).write_bytes(state(turn=8, order=11))
    _ = one.look()
    assert orders_in(tmp_path)[2:7] == (11, 3, 50, 30, 40), "The second time, a scout goes back."


def test_the_first_order_of_the_next_match_is_answered_too(tmp_path: Path, clock: Clock):
    one = Courier(tmp_path, 0.05, clock, clock.sleep)
    for mark in (77, 78):
        _ = (tmp_path / STATE).write_bytes(state(mark=mark))
        _ = one.look()
    assert one.orders == 2
    assert one.answers == {77: 1, 78: 1}
    assert orders_in(tmp_path)[0] == 78


def test_a_state_without_a_question_gets_no_answer(tmp_path: Path, clock: Clock):
    one = Courier(tmp_path, 0.05, clock, clock.sleep)
    _ = (tmp_path / STATE).write_bytes(state(order=0, who=-1))
    assert one.look()
    assert not (tmp_path / ORDERS).exists()


def test_half_a_state_is_never_read():
    whole = state()
    assert read_state(whole) is not None
    assert all(read_state(whole[:size]) is None for size in range(len(whole)))


def test_a_state_of_two_runs_is_never_read():
    first, second = state(turn=5), state(turn=6)
    assert read_state(first[:200] + second[200:]) is None


def test_it_waits_while_the_script_begins_the_file_again(tmp_path: Path, clock: Clock):
    one = Courier(tmp_path, 0.05, clock, clock.sleep)
    assert not one.look()
    assert one.not_whole == 1


def test_an_old_file_with_orders_is_removed_before_the_match(tmp_path: Path, clock: Clock):
    for name in (STATE, ORDERS):
        _ = (tmp_path / name).write_bytes(state())
    Courier(tmp_path, 0.05, clock, clock.sleep).run(10)
    assert not list(tmp_path.iterdir())


def test_it_ends_by_itself_after_the_match(tmp_path: Path, clock: Clock):
    one = Courier(tmp_path, 0.05, clock, clock.sleep)
    begun = clock.now

    def sleep(seconds: float) -> None:
        clock.sleep(seconds + 0.1)
        if one.states == 0:
            _ = (tmp_path / STATE).write_bytes(state())

    one.sleep = sleep
    one.run(9000)
    assert 240 < clock.now - begun < 260


def test_the_file_runs_alone(tmp_path: Path):
    """On the computer of the game there is only Python, and the program comes through its input."""
    source = Path(courier.__file__).read_bytes()
    command = [sys.executable, "-I", "-", str(tmp_path), "0.05", "50"]
    done = subprocess.run(command, input=source, capture_output=True, check=True)
    assert b'"orders": 0' in done.stdout
    assert b'"answered": {}' in done.stdout


def test_the_command_needs_the_local_settings(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    assert main(["--settings", str(tmp_path / "none.json")]) == 2
    assert "Stopped" in capsys.readouterr().err
