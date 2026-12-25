"""Reads the state that a script in the game writes, thinks, and answers with an order.

This file runs alone on the computer of the game, with nothing but Python there. So it imports nothing of ours.
"""

import json
import os
import struct
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast

STATE, ORDERS = "canticle-match.xsdat", "canticle-orders.xsdat"
NUMBERS = 8  # for each object: id, player, kind, x, y, hitpoints, target, action
STEP = 3.0  # tiles that a scout has to walk
_NAME = struct.pack("<i", 5) + b"state"
_HEAD = struct.Struct("<12i")  # five numbers and the count, each with its kind in front
_TAIL = struct.Struct("<5i")
_ANSWER = struct.Struct("<5i2f2i")
_IDLE_SECONDS = 240  # without a new state, after which the batch is over. Between two matches it takes one minute


@dataclass(frozen=True)
class State:
    """What the script saw in one run."""

    mark: int
    turn: int
    milliseconds: int
    order: int
    who: int
    objects: tuple[tuple[float, ...], ...]


def read_state(content: bytes) -> State | None:
    """Return the state in the file, or None when it is not whole."""
    at = content.rfind(_NAME) + len(_NAME)
    if at < len(_NAME) or len(content) < at + _HEAD.size:
        return None
    head = cast("tuple[int, ...]", _HEAD.unpack_from(content, at))
    mark, turn, milliseconds, order, who, count = head[1::2]
    end = at + _HEAD.size + 4 * count
    if head[::2] != (1, 1, 1, 1, 1, 5) or count % NUMBERS or len(content) < end + _TAIL.size:
        return None
    if _TAIL.unpack_from(content, end) != (1, turn, 1, mark, 0):
        return None
    numbers = cast("tuple[float, ...]", struct.unpack_from(f"<{count}f", content, at + _HEAD.size))
    objects = tuple(numbers[start : start + NUMBERS] for start in range(0, count, NUMBERS))
    return State(mark, turn, milliseconds, order, who, objects)


def place_for(state: State) -> tuple[float, float]:
    """Return a place beside the scout. Each scout goes there and back in turns."""
    _id, _player, _kind, x, y, *_rest = state.objects[state.who]
    return x + (STEP if (state.order - 1) // 10 % 2 == 0 else -STEP), y


def answer(state: State, thought: int, place: tuple[float, float]) -> bytes:
    """Return the file with the order. The mark and the number stand at both ends, so that half a file is seen."""
    return _ANSWER.pack(state.mark, state.turn, state.order, state.who, thought, *place, state.turn, state.mark)


@dataclass
class Courier:
    """Goes between the two files of one match."""

    folder: Path
    think_seconds: float
    clock: Callable[[], float] = time.monotonic
    sleep: Callable[[float], None] = time.sleep
    answered: tuple[int, int] = (0, 0)  # the mark of the match and the order
    seen: tuple[int, int] = (0, 0)  # the mark of the match and the state
    states: int = 0
    not_whole: int = 0
    orders: int = 0
    answers: dict[int, int] = field(default_factory=dict)  # by the mark of the match

    def look(self) -> bool:
        """Read the state once, answer a new question in it, and return whether the state was new."""
        since = self.clock()
        try:
            state = read_state((self.folder / STATE).read_bytes())
        except FileNotFoundError:
            state = None  # The script just begins it again.
        if state is None:
            self.not_whole += 1
            return False
        if (state.mark, state.turn) == self.seen:
            return False
        self.seen = state.mark, state.turn
        self.states += 1
        if state.order and (state.mark, state.order) != self.answered:
            self._answer(state, since)
        return True

    def _answer(self, state: State, since: float) -> None:
        place = place_for(state)
        self.sleep(max(0.0, self.think_seconds - (self.clock() - since)))
        unfinished = self.folder / f"{ORDERS}.part"
        thought = round((self.clock() - since) * 1000)
        _ = unfinished.write_bytes(answer(state, thought, place))
        _ = os.replace(unfinished, self.folder / ORDERS)  # noqa: PTH105 the same on both systems, and never half
        self.answered = state.mark, state.order
        self.orders += 1
        self.answers[state.mark] = self.answers.get(state.mark, 0) + 1

    def run(self, seconds: float) -> None:
        """Remove what an earlier match left, and go on until no new state comes any more, or the time is over."""
        for name in (STATE, ORDERS):
            (self.folder / name).unlink(missing_ok=True)
        until, last = self.clock() + seconds, None
        while self.clock() < until:
            if self.look():
                last = self.clock()
            elif last is not None and self.clock() - last > _IDLE_SECONDS:
                return
            self.sleep(0.001)


def main(arguments: list[str]) -> None:
    """Take the folder, the longest time in seconds, and the thinking time in milliseconds."""
    folder, seconds, think = arguments
    courier = Courier(Path(folder), float(think) / 1000)
    courier.run(float(seconds))
    counts = {"states": courier.states, "not_whole": courier.not_whole, "orders": courier.orders}
    print(json.dumps(counts | {"answered": courier.answers}))


if __name__ == "__main__":
    main(sys.argv[1:])
