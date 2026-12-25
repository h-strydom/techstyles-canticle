"""EXP-20261225-05: how many orders from outside move their unit in time."""

from collections.abc import Sequence
from dataclasses import dataclass

from first_tests.evidence import EvidenceError, Played, Verdict, gaps, middle

ORDERS = 150  # of each kind in a match
MATCHES = 2  # at each speed
IN_TIME = 500  # game milliseconds
NEEDED = 285
LOST = 2000
LOWEST_THOUGHT = 50  # milliseconds on the clock


@dataclass(frozen=True)
class Order:
    """One order from outside. All times are game milliseconds, except the thinking time."""

    asked: int  # when the script wrote the state that the answer names, or -1
    got: int
    moved: int
    thought: int

    @property
    def late(self) -> int | None:
        """How long it took from the state to the movement. None when the unit never moved, or too late to count."""
        if self.moved < 0 or self.moved - self.got > LOST:
            return None
        return self.moved - self.asked

    @property
    def in_time(self) -> bool:
        """Whether it counts for the mark."""
        return self.late is not None and self.late <= IN_TIME


def orders_of(match: Played) -> list[Order]:
    """Read the orders from outside.

    Raises:
        EvidenceError: Some are missing, or the program outside thought for a shorter time than the plan says.
    """
    found = match.numbers("outside")
    if [values[0] for values in found] != list(range(1, ORDERS + 1)):
        raise EvidenceError(f"{match.name} has {len(found)} orders from outside, and not {ORDERS}.")
    orders = [Order(asked, got, moved, thought) for _, _, asked, got, moved, thought in found]
    if any(order.got >= 0 and order.thought < LOWEST_THOUGHT for order in orders):
        raise EvidenceError(f"{match.name}: an answer came after less than {LOWEST_THOUGHT} ms of thinking.")
    return orders


def why_left_out(match: Played) -> str | None:
    """Say why a match does not count and is played again, or return None."""
    if match.frozen:
        return "the computer of the game stood still"
    if match.wrong_speed:
        return "it ran at another speed than the batch asks for"
    ((mark, *_),) = match.numbers("orders")
    if not match.answered.get(mark) and all(order.got < 0 for order in orders_of(match)):
        return "no order arrived, so the program outside did not run"
    moving = [f"{kind} {values[0]}" for kind in ("outside", "own") for values in match.numbers(kind) if values[1] != 1]
    if moving:
        return f"a scout did not stand before its order: {', '.join(moving[:5])}"
    return None


def _own_late(match: Played) -> list[int]:
    return [moved - given for _, _, given, moved in match.numbers("own") if moved >= 0]


def describe(match: Played) -> dict[str, object]:
    """Return the numbers of one match."""
    orders = orders_of(match)
    late = [order.late for order in orders if order.late is not None]
    left = [(IN_TIME - each) / match.speed for each in late]
    ((_mark, runs, half, foreign, objects),) = match.numbers("orders")
    numbers: dict[str, object] = {
        "speed": match.speed,
        "in time": sum(order.in_time for order in orders),
        "without movement": len(orders) - len(late),
        "between two runs": gaps(match),
        "runs": runs,
        "half answers": half,
        "answers of another match": foreign,
        "objects": objects,
    }
    if late:
        numbers |= {
            "from state to movement": {"middle": middle(late), "slowest 5%": middle(late, 0.95)},
            "from state to order": middle(order.got - order.asked for order in orders if order.got >= 0),
            "from order to movement": middle(order.moved - order.got for order in orders if order.late is not None),
            "own order to movement": middle(_own_late(match)),
            "thinking on the clock": middle(order.thought for order in orders if order.got >= 0),
            # An answer that comes later by this can still be in time. Below 0 it was late already.
            "time left on the clock": {"middle": middle(left), "shortest 5%": middle(left, 0.05)},
        }
    return numbers


def judge(matches: Sequence[Played], speed: int = 2) -> Verdict:
    """Apply the mark of the plan at one speed. Only speed 2 decides."""
    counted = [match for match in matches if match.speed == speed and why_left_out(match) is None]
    if len(counted) != MATCHES:
        return Verdict("undecided", f"{len(counted)} of {MATCHES} matches at speed {speed} count")
    in_time = sum(order.in_time for match in counted for order in orders_of(match))
    why = f"{in_time} of {MATCHES * ORDERS} orders in time at speed {speed}, and {NEEDED} are needed"
    return Verdict("pass" if in_time >= NEEDED else "fail", why)


def speed_for_tests(matches: Sequence[Played]) -> int | None:
    """Return the highest speed at which it and all lower ones reach the mark. None when speed 2 does not."""
    best = None
    for speed in (2, 4, 8):
        if judge(matches, speed).outcome != "pass":
            break
        best = speed
    return best
