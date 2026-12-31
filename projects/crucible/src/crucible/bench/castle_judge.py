"""Says of each version of a castle match whether it is proven, wrong, or could not be measured.

What counts is what stands, what is available and the state of a research. `xsTrainObject` and `xsInitiateResearch`
say yes to every player, also one with nothing, as seen in the game on 2026-12-31.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from crucible.bench.castle import BY_ITSELF, CONTROL, NOTHING, TAKEN, CastlePlan, Holder
from crucible.bench.castle_script import (
    AGAIN_STAGE,
    CASTLE_STAGE,
    DARK_STAGE,
    FEUDAL_STAGE,
    FIELDS,
    FORM,
    IMPERIAL_STAGE,
    RESEARCHED_STAGE,
    SHOWN,
    TRAINED_STAGE,
    slots,
)
from crucible.bench.judge import NOT_MEASURABLE, PROVEN, WRONG, Verdict
from crucible.bench.plan import Subject
from crucible.bench.result import Values

_READY, _DONE, _DISABLED = 1, 3, -1  # cTechState
_CASTLE_AGE, _IMPERIAL_AGE = 2, 3
_ALIKE = 0.001
# The age of each reading before the Imperial Age, by its number in the game's ages, the Dark Age being 0.
_EARLY = {DARK_STAGE: 0, FEUDAL_STAGE: 1, CASTLE_STAGE: _CASTLE_AGE, TRAINED_STAGE: _CASTLE_AGE}


@dataclass(frozen=True)
class Read:
    """What was read about one unit of one player: by stage and field."""

    values: Mapping[tuple[int, str], float]

    def at(self, stage: int, field: str) -> float:
        return self.values[stage, field]

    def elite(self, stage: int) -> bool:
        """Say whether the unit that stands is what the player's own Elite unit is.

        Both are of one player at one time, so the bonuses of his civilization and of his age are in both.
        """
        return self.at(stage, "hp") > 0 and all(
            abs(self.at(stage, each) - self.at(stage, FORM + each)) < _ALIKE for each in SHOWN
        )

    def another(self) -> bool:
        """Say whether the second training put a unit out. An order says yes also when nothing comes of it."""
        return self.at(AGAIN_STAGE, "count") > self.at(RESEARCHED_STAGE, "count")

    def became_elite(self, before: int, after: int) -> bool:
        return not self.elite(before) and self.elite(after)


def reads(found: CastlePlan, values: Values) -> dict[tuple[int, str], Read]:
    """Give what was read, by player and piece. A stage that was not written is missing."""
    return {
        (holder.player, unit.key): Read(
            {
                (stage, field): values[n * len(FIELDS) + place, stage]
                for place, field in enumerate(FIELDS)
                for stage in range(CASTLE_STAGE, FEUDAL_STAGE + 1)
                if (n * len(FIELDS) + place, stage) in values
            }
        )
        for n, (holder, unit, _) in enumerate(slots(found))
    }


def _faults(checks: Mapping[str, bool]) -> str:
    return "; ".join(said for said, holds in checks.items() if not holds)


def _control(read: Read) -> str:
    """Say why the unit's own civilization did not show what it must, or nothing."""
    return _faults(
        {
            "the ages did not come": (read.at(CASTLE_STAGE, "age"), read.at(IMPERIAL_STAGE, "age"))
            == (_CASTLE_AGE, _IMPERIAL_AGE),
            "it could not train the unit": read.at(CASTLE_STAGE, "available") == 1
            and read.at(TRAINED_STAGE, "count") >= 1
            and read.at(TRAINED_STAGE, "hp") > 0,
            "it could not research the Elite form": read.at(IMPERIAL_STAGE, "state") == _READY
            and read.at(RESEARCHED_STAGE, "state") == _DONE,
            "what is read does not show that it became Elite": read.became_elite(IMPERIAL_STAGE, RESEARCHED_STAGE),
            "a unit that is trained afterwards is not there or not Elite": read.another() and read.elite(AGAIN_STAGE),
        }
    )


def _nothing(read: Read) -> bool:
    """Say whether a civilization with nothing could not train the unit at any time, as it must be."""
    return not any(
        read.values.get((stage, each), 0)
        for stage in range(CASTLE_STAGE, AGAIN_STAGE + 1)
        for each in ("available", "count")
    )


def _taken(read: Read) -> str:
    stages = (CASTLE_STAGE, RESEARCHED_STAGE, AGAIN_STAGE)
    return _faults(
        {
            "the unit can still be trained": not any(read.at(s, "available") for s in stages)
            and not read.at(AGAIN_STAGE, "count"),
            "the research of the Elite form is still there": all(
                read.at(s, "state") == _DISABLED for s in (IMPERIAL_STAGE, RESEARCHED_STAGE, AGAIN_STAGE)
            ),
        }
    )


def _trains(read: Read) -> bool:
    return read.at(CASTLE_STAGE, "available") == 1 and read.at(TRAINED_STAGE, "count") >= 1


def _plain(read: Read, age: int) -> str:
    """Say what a borrowed unit without an Elite form did not do. `age` is when its own civilization has it."""
    before = [stage for stage, then in _EARLY.items() if then < age]
    return _faults(
        {
            "it can be trained before its own civilization has it": not any(read.at(s, "available") for s in before)
            # The first order is given in the Castle Age: what only the Imperial Age brings must not come of it.
            and not (age > _CASTLE_AGE and read.at(TRAINED_STAGE, "count")),
            "it cannot be trained": read.at(AGAIN_STAGE, "available") == 1 and read.at(AGAIN_STAGE, "count") >= 1,
        }
    )


def _borrowed(read: Read) -> str:
    """Say what a borrowed unit with its research did not do."""
    return _faults(
        {
            "it cannot be trained": _trains(read),
            "the research was not there in the Imperial Age": read.at(IMPERIAL_STAGE, "state") == _READY,
            "the research did not run": read.at(RESEARCHED_STAGE, "state") == _DONE,
            "it did not become Elite by the research": read.became_elite(IMPERIAL_STAGE, RESEARCHED_STAGE),
            "a unit that is trained afterwards is not there or not Elite": read.another() and read.elite(AGAIN_STAGE),
        }
    )


def _by_itself(read: Read) -> str:
    return _faults(
        {
            "it cannot be trained": _trains(read),
            "it did not become Elite with the Imperial Age": read.became_elite(TRAINED_STAGE, IMPERIAL_STAGE),
            "a unit that is trained afterwards is not there or not Elite": read.another() and read.elite(AGAIN_STAGE),
        }
    )


def _verdict(found: CastlePlan, all_read: Mapping[tuple[int, str], Read], subject: Subject) -> Verdict:
    holders = {each.player: each for each in found.holders}
    holder: Holder = holders[subject.player]
    control = next(
        (
            all_read[each.player, subject.key]
            for each in found.holders
            if each.role == CONTROL and subject.key in each.units
        ),
        None,
    )
    read = all_read[subject.player, subject.key]
    if control and (why := _control(control)):
        return Verdict(subject, NOT_MEASURABLE, f"the control: {why}")
    unit = found.unit(subject.key)
    if not unit.research:
        why = _plain(read, unit.age)
    elif holder.role == TAKEN:
        why = _taken(read)
    elif holder.role == BY_ITSELF:
        why = _by_itself(read)
    else:
        why = _borrowed(read)
    return Verdict(subject, WRONG if why else PROVEN, why)


def blind(found: CastlePlan, values: Values) -> list[str]:
    """Name the players with nothing who could train a unit all the same, so that the match proves nothing."""
    all_read = reads(found, values)
    return [
        f"{key} for {holder.civilization}"
        for holder in found.holders
        if holder.role == NOTHING
        for key in holder.units
        if not _nothing(all_read[holder.player, key])
    ]


def judge(found: CastlePlan, values: Values) -> list[Verdict]:
    """Give the verdict on each version of a match."""
    all_read = reads(found, values)
    verdicts: list[Verdict] = []
    for subject in found.subjects:
        try:
            verdicts.append(_verdict(found, all_read, subject))
        except KeyError:
            verdicts.append(Verdict(subject, NOT_MEASURABLE, "the match ended before all was read"))
    return verdicts
