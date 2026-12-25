"""EXP-20261225-07 and 14: how much more archers win when they step back between their shots."""

import math
import statistics
from collections.abc import Sequence
from dataclasses import dataclass

from first_tests.evidence import EvidenceError, Played, Verdict, gaps, middle

MATCHES = 8  # at each speed
FIGHTS = 80  # in a match
ARCHERS = 8
RELOAD = 2000
AFTER_FIRST = 1000  # the first volley is left out
MOST_AT_END = FIGHTS // 20
NEEDED = 2.0
KEPT_SHOTS = 0.9
GAINED = 4000  # game milliseconds
T_95 = 2.3646  # the t distribution with 7 degrees of freedom, two-sided
T_95_WELCH = {7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145}  # by degrees
ONE_SOLDIER = 1.0  # EXP-20261225-14: less than this is no difference that matters
ARCHER, MAN_AT_ARMS = 4, 75
EXPECTED = {ARCHER: (0.96, 4.0, 2.0), MAN_AT_ARMS: (0.96, 0.0, 2.0)}  # speed, range, reload, as the plan calculates


@dataclass(frozen=True)
class Fight:
    """One fight. Times are game milliseconds after its start, and -1 for never."""

    lane: int
    number: int
    way: int  # 0 standing, 1 stepping back
    setting: int
    side: int
    toward: int
    men: int
    men_left: int
    archers_left: int
    ended: int
    first_damage: int
    first_hit: int  # on an archer
    at_end: int  # of the lane
    steps: int
    noted: int
    damage: tuple[tuple[float, float, float], ...]  # before the first hit: when, how much, and how many men live then

    @property
    def score(self) -> int:
        """Men-at-arms killed minus archers lost."""
        return (self.men - self.men_left) - (ARCHERS - self.archers_left)

    @property
    def won(self) -> bool:
        """Whether the archers won."""
        return self.men_left == 0 and self.archers_left > 0

    def reloads(self) -> list[float]:
        """Return the damage in each whole reload before the first hit on an archer.

        A reload in which a man dies is left out, because arrows on a dying man show as less damage.
        """
        if self.first_damage < 0:
            return []
        start = self.first_damage + AFTER_FIRST
        end = self.first_hit if self.first_hit >= 0 else self.ended
        found: list[float] = []
        for number in range(max(0, end - start) // RELOAD):
            since = start + number * RELOAD
            before = min([self.men, *(alive for when, _, alive in self.damage if when < since)])
            during = [(amount, alive) for when, amount, alive in self.damage if since <= when < since + RELOAD]
            if all(alive == before for _, alive in during):
                found.append(sum(amount for amount, _ in during))
        return found

    @property
    def free_time(self) -> float:
        """How long the archers shot before one of them was hit. Without end when none was."""
        if self.first_hit < 0:
            return math.inf
        return self.first_hit - self.first_damage if self.first_damage >= 0 else 0


def fights_of(match: Played) -> list[Fight]:
    """Read all fights of a match.

    Raises:
        EvidenceError: One is missing, its notes are not whole, or the units are not those of the plan.
    """
    for _player, kind, speed, reach, reload, *_ in match.values("unit"):
        found = tuple(round(float(value), 2) for value in (speed, reach, reload) if isinstance(value, float | int))
        if found != EXPECTED[int(str(kind))]:
            raise EvidenceError(f"{match.name}: unit {kind} has speed, range and reload {found}. Calculate again.")
    fights: list[Fight] = []
    for values in match.values("fight"):
        *numbers, notes = values
        if not isinstance(notes, tuple) or not all(isinstance(number, int) for number in numbers):
            raise EvidenceError(f"{match.name}: a fight has another form.")
        whole = [int(str(number)) for number in numbers]
        damage = tuple(zip(notes[::3], notes[1::3], notes[2::3], strict=True))
        fights.append(Fight(*whole, damage=damage))
    if len(fights) != FIGHTS or not match.values("done"):
        raise EvidenceError(f"{match.name} has {len(fights)} fights, and not {FIGHTS}.")
    if any(fight.noted != len(fight.damage) for fight in fights):
        raise EvidenceError(f"{match.name}: the script had no room for all damage of a fight.")
    return fights


def why_left_out(match: Played) -> str | None:
    """Say why a match does not count and is played again, or return None."""
    if match.wrong_speed:
        return "it ran at another speed than the batch asks for"
    at_end = sum(fight.at_end for fight in fights_of(match))
    return f"{at_end} squads came to the end of their lane" if at_end > MOST_AT_END else None


def _mean_score(fights: Sequence[Fight]) -> float:
    return statistics.fmean(fight.score for fight in fights)


def difference(fights: Sequence[Fight]) -> float:
    """Return the main measure of one match: stepping back minus standing."""
    return _mean_score([each for each in fights if each.way]) - _mean_score([each for each in fights if not each.way])


def kept_shots(stepping: Sequence[Fight], standing: Sequence[Fight]) -> float:
    """Return the damage in a reload when stepping back, as a part of that when standing."""
    parts = [[each for fight in fights for each in fight.reloads()] for fights in (stepping, standing)]
    if not all(parts):
        raise EvidenceError("No fight has a whole reload that can be compared.")
    return statistics.fmean(parts[0]) / statistics.fmean(parts[1])


def gained_time(stepping: Sequence[Fight], standing: Sequence[Fight]) -> float:
    """Return how much later the first archer is hit, as the middle of all fights."""
    return middle(fight.free_time for fight in stepping) - middle(fight.free_time for fight in standing)


def judge(matches: Sequence[Played], speed: int = 2, *, needs_good_steps: bool = True) -> Verdict:
    """Apply the marks of the plan at one speed. Only speed 2 decides.

    EXP-20261225-07 calls a small gain a fail only when the script stepped back well. EXP-20261225-14 does not ask that.
    """
    counted = [fights_of(match) for match in matches if match.speed == speed and why_left_out(match) is None]
    if len(counted) != MATCHES:
        return Verdict("undecided", f"{len(counted)} of {MATCHES} matches at speed {speed} count")
    differences = [difference(fights) for fights in counted]
    average = statistics.fmean(differences)
    half = T_95 * statistics.stdev(differences) / math.sqrt(MATCHES)
    fights = [fight for each in counted for fight in each]
    stepping, standing = [each for each in fights if each.way], [each for each in fights if not each.way]
    kept, gained = kept_shots(stepping, standing), gained_time(stepping, standing)
    why = (
        f"gain {average:.2f}, from {average - half:.2f} to {average + half:.2f};"
        f" {kept:.0%} of the shots kept, and hit {gained / 1000:.1f} s later"
    )
    if average >= NEEDED and average - half > 0:
        return Verdict("pass", why)
    if average + half < NEEDED:
        well = not needs_good_steps or (kept >= KEPT_SHOTS and gained >= GAINED)
        return Verdict("fail" if well else "undecided", why if well else f"it did not step back well: {why}")
    return Verdict("undecided", why)


def _differences(matches: Sequence[Played], speed: int) -> list[float]:
    counted = [match for match in matches if match.speed == speed and why_left_out(match) is None]
    if len(counted) != MATCHES:
        raise EvidenceError(f"{len(counted)} of {MATCHES} matches at speed {speed} count, so nothing is compared.")
    return [difference(fights_of(match)) for match in counted]


def compare(earlier: Sequence[Played], now: Sequence[Played], speed: int = 2) -> Verdict:
    """Say what is left of an earlier gain: the same, smaller, gone, larger or unclear, as EXP-20261225-14 fixes it."""
    before, after = _differences(earlier, speed), _differences(now, speed)
    errors = [statistics.variance(each) / MATCHES for each in (before, after)]
    lost = statistics.fmean(before) - statistics.fmean(after)
    # Two equal spreads give 14 degrees of freedom, and one without any gives 7. The part after the point is dropped.
    degrees = sum(errors) ** 2 / sum(error**2 / (MATCHES - 1) for error in errors) if any(errors) else 14
    half = T_95_WELCH[min(14, max(7, int(degrees + 1e-9)))] * math.sqrt(sum(errors))
    most_now = statistics.fmean(after) + T_95 * math.sqrt(errors[1])
    if most_now < ONE_SOLDIER:
        outcome = "gone"
    elif lost - half >= -ONE_SOLDIER and lost + half <= ONE_SOLDIER:
        outcome = "the same"
    elif lost - half > 0 and lost >= ONE_SOLDIER:
        outcome = "smaller"
    elif lost + half < 0 and lost <= -ONE_SOLDIER:
        outcome = "larger"
    else:
        outcome = "unclear"
    return Verdict(outcome, f"earlier minus now {lost:.2f}, from {lost - half:.2f} to {lost + half:.2f}")


def settings(matches: Sequence[Played]) -> list[dict[str, object]]:
    """Compare the settings of the trials with standing archers against as many men, and mark the best one.

    That is the one with the best main measure among those that step back well. There may be none.
    """
    fights = [fight for match in matches for fight in fights_of(match)]
    found: list[tuple[int, float, float, float, int]] = []
    for setting in sorted({fight.setting for fight in fights if fight.way}):
        stepping = [fight for fight in fights if fight.way and fight.setting == setting]
        standing = [fight for fight in fights if not fight.way and fight.men == stepping[0].men]
        if not standing:
            raise EvidenceError(f"No standing archers fought against {stepping[0].men} men.")
        gain = _mean_score(stepping) - _mean_score(standing)
        found.append((setting, gain, kept_shots(stepping, standing), gained_time(stepping, standing), len(stepping)))
    well = {setting: gain for setting, gain, kept, gained, _ in found if kept >= KEPT_SHOTS and gained >= GAINED}
    best = max(well, key=lambda setting: well[setting], default=None)
    return [
        {
            "setting": setting,
            "fights": count,
            "gain": round(gain, 2),
            "shots kept": round(kept, 3),
            "hit later by": gained,
            "steps back well": setting in well,
            "best": setting == best,
        }
        for setting, gain, kept, gained, count in found
    ]


def _group(fights: Sequence[Fight]) -> dict[str, object]:
    reloads = [each for fight in fights for each in fight.reloads()]
    return {
        "fights": len(fights),
        "won": sum(fight.won for fight in fights),
        "killed minus lost": round(_mean_score(fights), 2),
        "with a whole reload": sum(bool(fight.reloads()) for fight in fights),
        "damage in a reload": round(statistics.fmean(reloads), 2) if reloads else None,
        "first hit after": middle(fight.free_time for fight in fights),
        "at the end of the lane": sum(fight.at_end for fight in fights),
    }


def describe(match: Played) -> dict[str, object]:
    """Return the numbers of one match, by the number of men, the way and the setting."""
    fights = fights_of(match)
    groups = sorted({(fight.men, fight.way, fight.setting) for fight in fights})
    numbers: dict[str, object] = {"speed": match.speed, "between two runs": gaps(match)}
    for men, way, setting in groups:
        some = [each for each in fights if (each.men, each.way, each.setting) == (men, way, setting)]
        numbers[f"{men} men, {'stepping back' if way else 'standing'}, setting {setting}"] = _group(some)
    return numbers
