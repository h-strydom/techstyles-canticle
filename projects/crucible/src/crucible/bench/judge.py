"""Says of each version of a match whether it is proven, wrong, or could not be measured."""

from collections.abc import Mapping
from dataclasses import dataclass, replace

from crucible.bench.expected import COSTS, applied, grown, whole
from crucible.bench.group import Chosen, Refused, choose
from crucible.bench.measures import (
    AGE,
    ATTRIBUTE,
    COUNT,
    HEALED,
    LAST_STAGE,
    TECH_COST,
    TECH_TIME,
    UNJUDGED,
    WATCH_STAGE,
    Key,
    Measure,
    measures,
)
from crucible.bench.plan import Line, Plan, Subject
from crucible.bench.result import Values
from crucible.civs.load import Catalogue
from crucible.civs.offer import digest
from crucible.civs.official import ATTRIBUTES
from crucible.give.sent import Sent, sent
from crucible.give.take import effects_of

PROVEN, WRONG, NOT_MEASURABLE = "proven", "wrong", "not measurable"
_ARMED = (ATTRIBUTES["armor"], ATTRIBUTES["attack"])


@dataclass(frozen=True)
class Verdict:
    """What a match showed about one version."""

    subject: Subject
    what: str
    why: str = ""


def tolerance(key: Key, expected: float) -> float:
    """Give how far a reading may be from what is expected. The wider ones are guesses for the first run."""
    if key.kind in (TECH_COST, TECH_TIME):
        return 1.0  # The game gives them as whole numbers.
    if whole(key):
        return 0.001
    if key.kind == HEALED:
        return max(2.0, 0.1 * abs(expected))  # The game heals in steps.
    return max(0.001, 0.001 * abs(expected))


def _stages(key: Key) -> tuple[int, ...]:
    if key.kind in (COUNT, HEALED):
        return (WATCH_STAGE,)
    if key.kind == "available":
        return (LAST_STAGE,)  # Whether a unit can be trained in an earlier age is the game's matter.
    return tuple(range(LAST_STAGE + 1))


@dataclass(frozen=True)
class _Match:
    plan: Plan
    values: Values
    lacks: Mapping[str, list[int]]
    at: Mapping[Line, int]  # A match has thousands of lines, so their numbers are looked up.

    def lacking(self, key: Key) -> bool:
        if key.kind != ATTRIBUTE or key.attribute not in _ARMED:
            return False
        return key.number in self.lacks.get(f"{key.attribute}:{key.damage_class}", [])

    def absent(self, key: Key, control: float) -> bool:
        """Say whether there is nothing to change. No price is below nought: the game reads -1 for none."""
        return self.lacking(key) or (key.kind == ATTRIBUTE and key.attribute in COSTS and control < 0)

    def value(self, player: int, key: Key, stage: int) -> float | None:
        number = self.at.get(Line(player, key))
        return None if number is None else self.values.get((number, stage))

    def grew(self, subject: Subject, key: Key, found: list[Measure], stage: int) -> tuple[float, float] | None:
        """Give control and reading of the age before, if no effect came to a whole number since then."""
        ages = [each.age for each in found if each.key == key]
        # Only a multiplication rounds. What is added stays the same amount, however the game's own number grows.
        multiplied = any(each.key == key and each.op == "times" and each.age <= stage - 2 for each in found)
        if not (whole(key) and multiplied) or stage - 1 in ages:
            return None
        control, got = self.value(subject.control, key, stage - 1), self.value(subject.player, key, stage - 1)
        if control is None or got is None or control <= 0:
            return None
        return control, got

    def age_fault(self, subject: Subject, stage: int) -> str:
        if stage == WATCH_STAGE:
            return ""
        for who in (subject.control, subject.player):
            if self.value(who, Key(AGE), stage) != max(stage - 1, 0):
                return f"stage {stage}: the age is missing or not the one that was asked for"
        return ""


def _compare(match: _Match, subject: Subject, found: list[Measure]) -> tuple[list[str], list[str]]:
    """Give what was wrong and what was missing."""
    wrong: list[str] = []
    missing: list[str] = []
    twist = subject.twisted
    unjudged = {each.key for each in found if each.op == UNJUDGED}
    for key in dict.fromkeys(each.key for each in found if each.key not in unjudged):
        for stage in _stages(key):
            control, got = match.value(subject.control, key, stage), match.value(subject.player, key, stage)
            if fault := match.age_fault(subject, stage):
                missing.append(fault)
                continue
            if control is None or got is None or (key.kind == HEALED and min(control, got) <= 0):
                missing.append(f"{key.kind} {key.number} stage {stage}: no reading")
                continue
            lacking = match.lacking(key)
            if lacking and control >= 0:
                said = f"the data says that it has no such class, and the control reads {control:g}"
                missing.append(f"{key.kind} {key.number}/{key.attribute}: {said}")
                continue
            # What a unit does not have, the game does not add to.
            unchanged = stage == 0 or match.absent(key, control)
            expected = control if unchanged else applied(key, control, found, stage - 1)
            if not unchanged and (before := match.grew(subject, key, found, stage)):
                expected = grown(before[1], before[0], control)
            if twist and stage == _stages(key)[-1]:
                twist = False
                expected += 1 + 2 * tolerance(key, expected)
            if abs(got - expected) <= tolerance(key, expected):
                continue
            said = f"{key.kind} {key.number}/{key.attribute} stage {stage}: expected {expected:g}, measured {got:g}"
            (missing if stage == 0 else wrong).append(said)
    return wrong, missing


def _shows(match: _Match, subject: Subject, effect: list[Measure]) -> bool:
    """Say whether some reading would differ without this effect."""
    for each in (each for each in effect if each.op != UNJUDGED):
        for stage in _stages(each.key):
            control = match.value(subject.control, each.key, stage)
            if stage == 0 or control is None or match.absent(each.key, control):
                continue
            with_it = applied(each.key, control, [each], LAST_STAGE)
            if abs(with_it - control) > tolerance(each.key, with_it):
                return True
    return False


def _as_played(catalogue: Catalogue, subject: Subject) -> Catalogue:
    """Give the catalogue with a trap's version as the match used it, if the piece was changed since."""
    piece = catalogue.pieces.get(subject.key)
    before = catalogue.retired.get(f"{subject.key}:{subject.version}")
    if not (subject.trap and piece and before and digest(before) == subject.effects):
        return catalogue
    then = replace(piece, versions={**piece.versions, subject.version: before})
    return replace(catalogue, pieces={**catalogue.pieces, subject.key: then}, then=True)


def _judge(catalogue: Catalogue, match: _Match, subject: Subject) -> Verdict:
    catalogue = _as_played(catalogue, subject)
    piece = catalogue.pieces.get(subject.key)
    if not piece or digest(effects_of(piece, subject.version)) != subject.effects:
        return Verdict(subject, NOT_MEASURABLE, "the piece changed after the match was made")
    chosen = choose(catalogue, subject.key, subject.version)
    if isinstance(chosen, Refused):
        return Verdict(subject, NOT_MEASURABLE, chosen.why)
    if sent(catalogue, effects_of(piece, subject.version)) != Sent(subject.delivered, subject.targets):
        return Verdict(subject, NOT_MEASURABLE, "what is given changed after the match was made")
    return _compared(catalogue, match, subject, chosen)


def _compared(catalogue: Catalogue, match: _Match, subject: Subject, chosen: Chosen) -> Verdict:
    wrong, missing = _compare(match, subject, list(chosen.measures))
    if wrong:
        return Verdict(subject, WRONG, "; ".join(wrong[:3]))
    if missing:
        return Verdict(subject, NOT_MEASURABLE, "; ".join(dict.fromkeys(missing[:3])))
    if subject.trap:
        return Verdict(subject, NOT_MEASURABLE, "it was to be expected wrongly and was not")
    for effect in effects_of(catalogue.piece(subject.key), subject.version):
        if not _shows(match, subject, measures(catalogue, effect)):
            return Verdict(subject, NOT_MEASURABLE, f"{effect.do} {effect.stat} changes nothing that was read")
    return Verdict(subject, PROVEN)


def judge(catalogue: Catalogue, plan: Plan, values: Values) -> list[Verdict]:
    """Give the verdict on each version of a match."""
    at = {line: number for number, line in enumerate(plan.lines)}
    match = _Match(plan, values, catalogue.lacks, at)
    return [_judge(catalogue, match, subject) for subject in plan.subjects]


def uncaught(verdicts: list[Verdict]) -> list[Verdict]:
    """Give the traps that did not come out wrong."""
    return [each for each in verdicts if each.subject.trap and each.what != WRONG]
