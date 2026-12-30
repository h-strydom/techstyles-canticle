"""Says of each version of a castle match whether it is proven, wrong, or could not be measured."""

from collections.abc import Mapping
from dataclasses import dataclass

from crucible.bench.castle import BY_ITSELF, CONTROL, NOTHING, TAKEN, CastlePlan, Holder
from crucible.bench.castle_script import (
    AGAIN_STAGE,
    CASTLE_STAGE,
    FIELDS,
    IMPERIAL_STAGE,
    RESEARCHED_STAGE,
    TRAINED_STAGE,
    slots,
)
from crucible.bench.judge import NOT_MEASURABLE, PROVEN, WRONG, Verdict
from crucible.bench.plan import Subject
from crucible.bench.result import Values

_READY, _DONE, _DISABLED = 1, 3, -1  # cTechState
_CASTLE_AGE, _IMPERIAL_AGE = 2, 3
_SHOWN = ("hp", "melee", "pierce", "range")


@dataclass(frozen=True)
class Read:
    """What was read about one unit of one player: by stage and field."""

    values: Mapping[tuple[int, str], float]

    def at(self, stage: int, field: str) -> float:
        return self.values[stage, field]

    def change(self, before: int, after: int) -> tuple[float, ...]:
        """Give what changed on the unit that stands."""
        return tuple(self.at(after, each) - self.at(before, each) for each in _SHOWN)


def reads(found: CastlePlan, values: Values) -> dict[tuple[int, str], Read]:
    """Give what was read, by player and piece. A stage that was not written is missing."""
    return {
        (holder.player, unit.key): Read(
            {
                (stage, field): values[n * len(FIELDS) + place, stage]
                for place, field in enumerate(FIELDS)
                for stage in range(CASTLE_STAGE, AGAIN_STAGE + 1)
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
            and read.at(CASTLE_STAGE, "trained") == 1
            and read.at(TRAINED_STAGE, "count") >= 1
            and read.at(TRAINED_STAGE, "hp") > 0,
            "it could not research the Elite form": read.at(IMPERIAL_STAGE, "state") == _READY
            and read.at(RESEARCHED_STAGE, "ordered") == 1
            and read.at(RESEARCHED_STAGE, "state") == _DONE,
            "nothing that is read changes with the Elite form": any(read.change(IMPERIAL_STAGE, RESEARCHED_STAGE)),
        }
    )


def _nothing(read: Read) -> bool:
    """Say whether a civilization with nothing could not train the unit, as it must be."""
    return not (
        read.at(CASTLE_STAGE, "available") or read.at(CASTLE_STAGE, "trained") or read.at(TRAINED_STAGE, "count")
    )


def _taken(read: Read) -> str:
    stages = (CASTLE_STAGE, RESEARCHED_STAGE, AGAIN_STAGE)
    return _faults(
        {
            "the unit can still be trained": not any(read.at(s, "available") for s in stages)
            and not read.at(AGAIN_STAGE, "trained")
            and not read.at(AGAIN_STAGE, "count"),
            "the research of the Elite form is still there": read.at(IMPERIAL_STAGE, "state") == _DISABLED
            and not read.at(RESEARCHED_STAGE, "ordered"),
        }
    )


def _trains(read: Read) -> bool:
    return (
        read.at(CASTLE_STAGE, "available") == 1
        and read.at(CASTLE_STAGE, "trained") == 1
        and read.at(TRAINED_STAGE, "count") >= 1
    )


def _borrowed(read: Read, control: Read | None) -> str:
    """Say what a borrowed unit with its research did not do. Without a control, any change counts as the Elite one."""
    changed = read.change(IMPERIAL_STAGE, RESEARCHED_STAGE)
    expected = control.change(IMPERIAL_STAGE, RESEARCHED_STAGE) if control else None
    return _faults(
        {
            "it cannot be trained": _trains(read),
            "the research was not there in the Imperial Age": read.at(IMPERIAL_STAGE, "state") == _READY,
            "the research did not run": read.at(RESEARCHED_STAGE, "ordered") == 1
            and read.at(RESEARCHED_STAGE, "state") == _DONE,
            f"the research changed the unit by {changed}, and {expected} for its own civilization": (
                changed == expected if expected else any(changed)
            ),
            "a unit that is trained afterwards is not Elite": all(
                read.at(AGAIN_STAGE, each) == read.at(RESEARCHED_STAGE, each) for each in _SHOWN
            ),
        }
    )


def _by_itself(read: Read, control: Read) -> str:
    changed = read.change(TRAINED_STAGE, IMPERIAL_STAGE)
    expected = control.change(IMPERIAL_STAGE, RESEARCHED_STAGE)
    return _faults(
        {
            "it cannot be trained": _trains(read),
            f"the Imperial Age changed the unit by {changed}, the Elite form is {expected}": changed == expected,
            "a unit that is trained afterwards is not Elite": all(
                read.at(AGAIN_STAGE, each) == read.at(IMPERIAL_STAGE, each) for each in _SHOWN
            ),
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
    if holder.role == TAKEN:
        why = _taken(read)
    elif holder.role == BY_ITSELF:
        assert control  # A by-itself player only stands in a match with controls.
        why = _by_itself(read, control)
    else:
        why = _borrowed(read, control)
    return Verdict(subject, WRONG if why else PROVEN, why)


def blind(found: CastlePlan, values: Values) -> list[str]:
    """Name the players with nothing who could train a unit all the same, so that the match proves nothing."""
    all_read = reads(found, values)
    return [
        f"{key} for {holder.civilization}"
        for holder in found.holders
        if holder.role == NOTHING
        for key in holder.units
        if (TRAINED_STAGE, "count") in all_read[holder.player, key].values
        and not _nothing(all_read[holder.player, key])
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
