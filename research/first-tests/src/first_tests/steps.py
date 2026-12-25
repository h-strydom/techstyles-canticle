"""EXP-20261225-13: what the steps alone give archers, when those that stand choose their targets in the same way."""

import math
import statistics
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from first_tests.evidence import EvidenceError, Played, Verdict, gaps
from first_tests.stepping import MATCHES, T_95, Fight, fights_of, kept_shots, why_left_out

__all__ = ["also", "describe", "judge", "why_left_out"]

KEEP, CHOOSE, STEP = 0, 1, 2
WAYS = {KEEP: "A, standing", CHOOSE: "B, standing and choosing again", STEP: "C, stepping back"}
KINDS = {(5, KEEP): 16, (5, CHOOSE): 16, (5, STEP): 16, (8, CHOOSE): 16, (8, STEP): 16}
KINDS_OF_A_TRIAL = {(5, KEEP): 40, (5, CHOOSE): 40}
NEEDED = 1.0
KEPT_SHOTS = 0.95
LEAST_STEPS = 3  # in a fight of C
MOST_WITHOUT_STEPS = 1  # of the 16 fights of a kind with C
LONGEST = 60_000
ARCHER = 4


@dataclass(frozen=True)
class Left:
    """One unit that was outside of its lane. Times are game milliseconds."""

    lane: int
    number: int
    kind: int
    unit: int
    first: int
    outside: int
    furthest: float  # tiles beyond the edge


def _is_trial(match: Played) -> bool:
    done = match.numbers("done")
    if len(done) != 1:
        raise EvidenceError(f"{match.name} did not come to its end.")
    return done[0][0] != 0


def _fights(match: Played) -> list[Fight]:
    """Read the fights of a match, and see that they are those of the plan: the kinds, the places and the steps."""
    fights = fights_of(match)
    wanted = KINDS_OF_A_TRIAL if _is_trial(match) else KINDS
    found = Counter((fight.men, fight.way, fight.side, fight.toward) for fight in fights)
    turns = [(side, toward) for side in (1, 2) for toward in (1, -1)]
    if found != {(*kind, *turn): count // 4 for kind, count in wanted.items() for turn in turns}:
        raise EvidenceError(f"{match.name} does not have the kinds of fight of the plan.")
    if len({(fight.lane, fight.number) for fight in fights}) != len(fights):
        raise EvidenceError(f"{match.name} has two fights in one lane and round.")
    if any(fight.steps for fight in fights if fight.way != STEP):
        raise EvidenceError(f"{match.name}: archers that shall stand stepped back.")
    for men, way in wanted:
        few = sum(fight.steps < LEAST_STEPS for fight in _some(fights, men, way))
        if way == STEP and few > MOST_WITHOUT_STEPS:
            raise EvidenceError(f"{match.name}: in {few} fights against {men}, C hardly stepped back.")
    return fights


def _some(fights: Sequence[Fight], men: int, way: int) -> list[Fight]:
    return [fight for fight in fights if (fight.men, fight.way) == (men, way)]


def _range(values: Sequence[float]) -> tuple[float, float, float]:
    """Return the average of one number for each match, and the ends of its 95% range."""
    average = statistics.fmean(values)
    half = T_95 * statistics.stdev(values) / math.sqrt(MATCHES)
    return average, average - half, average + half


def _text(values: Sequence[float]) -> str:
    average, low, high = _range(values)
    return f"{average:.2f}, from {low:.2f} to {high:.2f}"


def _score(fights: Sequence[Fight]) -> float:
    return statistics.fmean(fight.score for fight in fights)


def _gains(counted: Sequence[Sequence[Fight]], men: int, way: int, against: int) -> list[float]:
    return [_score(_some(fights, men, way)) - _score(_some(fights, men, against)) for fights in counted]


def _shots(counted: Sequence[Sequence[Fight]], way: int, against: int) -> float:
    """Return the damage in a reload against 5, as a part of that of another way."""
    fights = [fight for each in counted for fight in each]
    return kept_shots(_some(fights, 5, way), _some(fights, 5, against))


def _counted(matches: Sequence[Played], speed: int) -> list[Played]:
    return [match for match in matches if match.speed == speed and not _is_trial(match) and why_left_out(match) is None]


def judge(matches: Sequence[Played], speed: int = 2) -> Verdict:
    """Apply the marks of the plan at one speed. Only speed 2 decides."""
    unknown = [match.name for match in matches if match.computer_orders != 0]
    if unknown:
        return Verdict("undecided", f"nothing says that the computer players gave no orders in {', '.join(unknown)}")
    counted = [_fights(match) for match in _counted(matches, speed)]
    if len(counted) != MATCHES:
        return Verdict("undecided", f"{len(counted)} of {MATCHES} matches at speed {speed} count")
    gains = {men: _gains(counted, men, STEP, CHOOSE) for men in (5, 8)}
    kept = _shots(counted, CHOOSE, KEEP)
    why = (
        f"against 5 {_text(gains[5])}; against 8 {_text(gains[8])};"
        f" B minus A {_text(_gains(counted, 5, CHOOSE, KEEP))}; B has {kept:.1%} of the shots of A"
    )
    if kept < KEPT_SHOTS:
        return Verdict("undecided", f"B loses shots: {why}")
    passed = {men: _range(each)[0] >= NEEDED and _range(each)[1] > 0 for men, each in gains.items()}
    if all(passed.values()):
        return Verdict("pass", why)
    if _range(gains[5])[2] < NEEDED:
        return Verdict("fail", why)
    only = [str(men) for men, each in passed.items() if each]
    return Verdict("undecided", f"only against {only[0]}: {why}" if only else why)


def _left(match: Played) -> list[Left]:
    found: list[Left] = []
    for values in match.values("left"):
        *numbers, furthest = values
        whole = [each for each in numbers if isinstance(each, int)]
        if len(numbers) != 6 or len(whole) != 6 or not isinstance(furthest, float):  # noqa: PLR2004 as the script writes it
            raise EvidenceError(f"{match.name}: a note about a unit outside of its lane has another form.")
        found.append(Left(*whole, furthest=furthest))
    return found


def _stopped(fight: Fight) -> bool:
    return fight.ended >= LONGEST and fight.men_left > 0 and fight.archers_left > 0


def _group(fights: Sequence[Fight], left: Sequence[Left]) -> dict[str, object]:
    places = {(fight.lane, fight.number) for fight in fights}
    outside = [each for each in left if (each.lane, each.number) in places]
    return {
        "fights": len(fights),
        "won": sum(fight.won for fight in fights),
        "stopped with both alive": sum(map(_stopped, fights)),
        "killed minus lost": round(_score(fights), 2),
        "steps in a fight": round(statistics.fmean(fight.steps for fight in fights), 1),
        "fewest steps": min(fight.steps for fight in fights),
        "at the end of the lane": sum(fight.at_end for fight in fights),
        "fights with a unit outside of its lane": len({(each.lane, each.number) for each in outside}),
        "archers outside": sum(each.kind == ARCHER for each in outside),
        "men outside": sum(each.kind != ARCHER for each in outside),
        "longest outside, ms": max((each.outside for each in outside), default=0),
        "furthest outside, tiles": round(max((each.furthest for each in outside), default=0.0), 1),
    }


def describe(match: Played) -> dict[str, object]:
    """Return the numbers of one match, by the number of men and the way."""
    fights, left = _fights(match), _left(match)
    numbers: dict[str, object] = {"speed": match.speed, "between two runs": gaps(match)}
    if _is_trial(match):
        numbers["shots of B, as a part of A"] = round(_shots([fights], CHOOSE, KEEP), 3)
    for men, way in sorted({(fight.men, fight.way) for fight in fights}):
        numbers[f"{men} men, {WAYS[way]}"] = _group(_some(fights, men, way), left)
    return numbers


def _by_match(counted: Sequence[Sequence[Fight]], men: int, way: int, number: Callable[[Fight], int]) -> str:
    return _text([statistics.fmean(number(fight) for fight in _some(fights, men, way)) for fights in counted])


def also(matches: Sequence[Played], speed: int) -> dict[str, object]:
    """Return what the plan writes down without a mark, with the 95% ranges over the matches."""
    played = _counted(matches, speed)
    if len(played) != MATCHES:
        return {}
    counted = [_fights(match) for match in played]
    outside = {
        id(fight): (fight.lane, fight.number) in {(each.lane, each.number) for each in left}
        for fights, left in zip(counted, map(_left, played), strict=True)
        for fight in fights
    }
    numbers: dict[str, object] = {
        "choosing again, B minus A against 5": _text(_gains(counted, 5, CHOOSE, KEEP)),
        "shots of C, as a part of B": round(_shots(counted, STEP, CHOOSE), 3),
    }
    for men, way in KINDS:
        numbers[f"{men} men, {WAYS[way]}"] = {
            "men killed": _by_match(counted, men, way, lambda fight: fight.men - fight.men_left),
            "archers left": _by_match(counted, men, way, lambda fight: fight.archers_left),
            "won, of 1": _by_match(counted, men, way, lambda fight: int(fight.won)),
            "stopped with both alive, of 1": _by_match(counted, men, way, lambda fight: int(_stopped(fight))),
            "at the end of the lane, of 1": _by_match(counted, men, way, lambda fight: fight.at_end),
            "with a unit outside of its lane, of 1": _by_match(
                counted, men, way, lambda fight: int(outside[id(fight)])
            ),
        }
    return numbers
