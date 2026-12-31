"""Tests of their own: how to hold an ally who shows you nothing (#4382).

Allies share what they see in Return of Rome, and unshared.py did not part it. A tester saw allies dark on maps without
a trigger about sight, and lit where a trigger set resource 50, even to 0. So one map has no such trigger, and each
effect has a map of its own, because one may work for all allies at once. The last map is Capture as it was before the
trigger.
"""

from pathlib import Path

from ror_missions import unshared
from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions
from ror_missions.layout import ENDING, convert, short_name
from ror_missions.original_files import kept_texts
from ror_missions.sight_rows import ALLY, BRONZE_AGE, IRON_AGE, NEUTRAL, RowMap, Way, built
from scenarios.library import Scenario, Trigger, new_trigger, saved

LATER = 20  # Seconds: late enough to see first how it was before.
MISSION = "yamato-3"


def _at(scenario: Scenario, seconds: int, what: str, *, again: bool = False) -> Trigger:
    trigger = new_trigger(scenario, what)
    trigger.looping = again
    _ = trigger.new_condition.timer(timer=seconds)
    return trigger


def _stances(trigger: Trigger, one: int, other: int, stance: int) -> None:
    for source, target in ((one, other), (other, one)):
        _ = trigger.new_effect.change_diplomacy(diplomacy=stance, source_player=source, target_player=target)


def _unseen(trigger: Trigger, one: int, other: int) -> None:
    for source, target in ((one, other), (other, one)):
        _ = trigger.new_effect.set_player_visibility(
            source_player=source, target_player=target, visibility_state=unshared.INVISIBLE
        )


def _no_resource(trigger: Trigger, player: int) -> None:
    _ = trigger.new_effect.modify_resource(
        quantity=0, tribute_list=unshared.SHARES_SIGHT, source_player=player, operation=unshared.SET
    )


def _ally_later(scenario: Scenario, person: int, number: int) -> None:
    _stances(_at(scenario, 5, "allies by trigger"), person, number, ALLY)


def _neutral_later(scenario: Scenario, person: int, number: int) -> None:
    _stances(_at(scenario, LATER, "neutral by trigger"), person, number, NEUTRAL)


def _unseen_at_once(scenario: Scenario, person: int, number: int) -> None:
    _unseen(_at(scenario, 1, "unseen at once"), person, number)


def _unseen_later(scenario: Scenario, person: int, number: int) -> None:
    _unseen(_at(scenario, LATER, "unseen later"), person, number)


def _unseen_often(scenario: Scenario, person: int, number: int) -> None:
    _unseen(_at(scenario, LATER, "unseen often", again=True), person, number)


def _cut_then_ally(scenario: Scenario, person: int, number: int) -> None:
    _unseen(_at(scenario, LATER, "cut"), person, number)
    _stances(_at(scenario, LATER + 2, "cut: neutral"), person, number, NEUTRAL)
    _stances(_at(scenario, LATER + 4, "cut: allies again"), person, number, ALLY)


def _yours_is_none(scenario: Scenario, person: int, _number: int) -> None:
    _no_resource(_at(scenario, LATER, "your resource 50 is 0", again=True), person)


def _his_is_none(scenario: Scenario, _person: int, number: int) -> None:
    _no_resource(_at(scenario, LATER, "his resource 50 is 0", again=True), number)


MAPS = (
    RowMap(
        "plain",
        (
            Way("As-now", "allies, nothing done"),
            Way("They-ally", "he calls you ally, you call him neutral", yours=NEUTRAL),
            Way("You-ally", "you call him ally, he calls you neutral", his=NEUTRAL),
            Way("Neutrals", "neutral both ways, no man attacks", yours=NEUTRAL, his=NEUTRAL, calm=True),
            Way("Ally-later", "neutral, allies by trigger at 0:05", yours=NEUTRAL, his=NEUTRAL, does=_ally_later),
            Way("Made-neutral", "allies, neutral by trigger at 0:20", does=_neutral_later),
            Way("Victory-on", "allies, his allied victory on", victory=True),
        ),
    ),
    RowMap(
        "visibility",
        (
            Way("Untouched", "allies, nothing done for him"),
            Way("Unseen-first", "unseen at 0:01", does=_unseen_at_once),
            Way("Unseen-later", "unseen at 0:20", does=_unseen_later),
            Way("Unseen-often", "unseen every 20 seconds", does=_unseen_often),
            Way("Cut-ally", "unseen at 0:20, neutral 0:22, allies 0:24", does=_cut_then_ally),
        ),
    ),
    RowMap(
        "your-50",
        (Way("Yours-first", "your resource 50 is 0 from 0:20", does=_yours_is_none), Way("Other", "nothing for him")),
    ),
    RowMap(
        "his-50",
        (Way("His-first", "his resource 50 is 0 from 0:20", does=_his_is_none), Way("Other", "nothing for him")),
    ),
    RowMap(
        "iron",
        (
            Way("Bronze-ally", "you in the Iron Age, he in the Bronze Age", age=BRONZE_AGE),
            Way("Iron-ally", "you both in the Iron Age", age=IRON_AGE),
        ),
        your_age=IRON_AGE,
    ),
)


def _without_the_trigger(scenario: Scenario) -> None:
    for trigger in scenario.trigger_manager.triggers:
        if trigger.name.endswith("do not share what they see"):
            trigger.enabled = False


def _capture(folder: Path, target: Path) -> None:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == MISSION)
    made = folder / f"{MISSION}{ENDING}"
    _ = convert(mission, folder, switched_on(), kept_texts(KEPT), last=_without_the_trigger)
    _ = made.rename(target)


def save(folder: Path) -> list[Path]:
    """Save the maps. It never writes over a file.

    Raises:
        FileExistsError: a file is there already.
    """
    targets = [folder / f"canticle-sight-{name}{ENDING}" for name in (*(each.name for each in MAPS), "capture")]
    for target in targets:
        if target.exists():
            raise FileExistsError(f"{target} exists already. Remove it, or name another folder.")
    folder.mkdir(parents=True, exist_ok=True)
    for rows, target in zip(MAPS, targets[:-1], strict=True):
        saved(built(rows), target)
    _capture(folder, targets[-1])
    return targets
