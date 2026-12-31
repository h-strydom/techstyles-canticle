"""A test of its own: seven ways to hold an ally who shows you nothing, side by side on one map (#4382).

Allies share what they see in Return of Rome, and neither effect of unshared.py parted it. Each row of the map is one
way, with a player of that name. In the west are his House and a man who walks, which you see only by his sight. Far
from them a man of yours stands beside one of his, to show whether they fight.
"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from ror_missions import unshared
from ror_missions.our_scripts import script
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger, saved
from scenarios.rome import COLOURS, Seat, Spot, for_rome, lay, place, set_stance

SIZE = 168
ALLY, NEUTRAL = 0, 1
CLUBMAN, HOUSE, TOWN_CENTER = 281, 70, 109
DEEP_WATER, GRASS = 22, 0
NO_ATTACK = 3  # A stance of a unit.
FIRST_ROW, APART = 14, 22  # Tiles. Far enough that nothing of one row sees another.
HOUSE_AT, MEETING = 16, 90  # Tiles from the west. A man sees 4 tiles.
STEP = 6  # Seconds that the walking man has for one way of his walk.
SEEN_BY = 30  # Seconds: when the lines say how he counts.


@dataclass(frozen=True)
class Way:
    name: str
    yours: int  # How you see him, in the file.
    his: int  # How he sees you, in the file.
    what: str


WAYS = (
    Way("As-now", ALLY, ALLY, "allies both ways, nothing done"),
    Way("They-ally", NEUTRAL, ALLY, "he calls you ally, you call him neutral"),
    Way("You-ally", ALLY, NEUTRAL, "you call him ally, he calls you neutral"),
    Way("Neutrals", NEUTRAL, NEUTRAL, "neutral both ways, no man attacks"),
    Way("Ally-later", NEUTRAL, NEUTRAL, "allies by trigger at 0:05"),
    Way("Cut-ally", ALLY, ALLY, "sight cut at 0:02, neutral at 0:04, allies again at 0:06"),
    Way("Cut-often", ALLY, ALLY, "sight cut again every 5 seconds"),
)


def _row(number: int) -> int:
    return FIRST_ROW + APART * number


def _stances(trigger: Trigger, one: int, other: int, stance: int) -> None:
    for source, target in ((one, other), (other, one)):
        _ = trigger.new_effect.change_diplomacy(diplomacy=stance, source_player=source, target_player=target)


def _at(scenario: Scenario, seconds: int, what: str) -> Trigger:
    trigger = new_trigger(scenario, what)
    _ = trigger.new_condition.timer(timer=seconds)
    return trigger


def _cut(trigger: Trigger, person: int, number: int) -> None:
    for source, target in ((person, number), (number, person)):
        _ = trigger.new_effect.set_player_visibility(
            source_player=source, target_player=target, visibility_state=unshared.INVISIBLE
        )
        _ = trigger.new_effect.modify_resource(
            quantity=0, tribute_list=unshared.SHARES_SIGHT, source_player=source, operation=unshared.SET
        )


def _later(scenario: Scenario, person: int, number: int) -> None:
    _stances(_at(scenario, 5, "Ally-later"), person, number, ALLY)


def _cut_ally(scenario: Scenario, person: int, number: int) -> None:
    _cut(_at(scenario, 2, "Cut-ally: cut"), person, number)
    _stances(_at(scenario, 4, "Cut-ally: neutral"), person, number, NEUTRAL)
    _stances(_at(scenario, 6, "Cut-ally: allies"), person, number, ALLY)


def _cut_often(scenario: Scenario, person: int, number: int) -> None:
    again = _at(scenario, 5, "Cut-often")
    again.looping = True
    _cut(again, person, number)


DONE_BY_TRIGGER: dict[str, Callable[[Scenario, int, int], None]] = {
    "Ally-later": _later,
    "Cut-ally": _cut_ally,
    "Cut-often": _cut_often,
}


def _walk(scenario: Scenario, number: int, man: int, row: int) -> None:
    """Send him to and fro for ever."""
    for start, x in ((1, HOUSE_AT + 5), (1 + STEP, HOUSE_AT - 5)):
        go = _at(scenario, 2 * STEP, f"player {number} walks to {x}")
        go.looping = True
        go.enabled = False
        _ = go.new_effect.task_object(source_player=number, selected_object_ids=[man], location_x=x, location_y=row + 4)
        _ = _at(scenario, start, f"player {number} starts to {x}").new_effect.activate_trigger(trigger_id=go.trigger_id)


def _line(scenario: Scenario, text: str, *, shown: bool) -> Trigger:
    line = new_trigger(scenario, text)
    line.description = line.short_description = text
    line.display_on_screen = line.display_as_objective = True
    line.enabled = shown
    _ = line.new_condition.timer(timer=FOREVER)
    return line


def _fell(scenario: Scenario, name: str, men: tuple[tuple[int, int], ...], row: int) -> None:
    look = new_trigger(scenario, f"{name}: a man of the meeting fell")
    _ = look.new_condition.timer(timer=3)
    for count, (owner, _man) in enumerate(men):
        if count:
            _ = look.new_condition.or_()
        _ = look.new_condition.objects_in_area(
            quantity=1,
            object_list=CLUBMAN,
            source_player=owner,
            area_x1=MEETING - 6,
            area_y1=row - 6,
            area_x2=MEETING + 8,
            area_y2=row + 6,
            inverted=1,
        )
    _ = look.new_effect.activate_trigger(trigger_id=_line(scenario, f"{name}: THEY FIGHT", shown=False).trigger_id)


def _built_row(scenario: Scenario, number: int, way: Way, row: int) -> None:
    person, player = 1, number
    set_stance(scenario, person, player, way.yours)
    set_stance(scenario, player, person, way.his)
    _ = place(scenario, player, HOUSE, Spot(HOUSE_AT, row))
    walker = place(scenario, player, CLUBMAN, Spot(HOUSE_AT - 4.5, row + 4.5))
    _walk(scenario, player, walker, row)
    mine = place(scenario, person, CLUBMAN, Spot(MEETING + 0.5, row + 0.5))
    his = place(scenario, player, CLUBMAN, Spot(MEETING + 2.5, row + 0.5))
    if way.name == "Neutrals":
        calm = _at(scenario, 0, "Neutrals: no man attacks")
        for owner, man in ((person, mine), (player, his)):
            _ = calm.new_effect.change_object_stance(
                source_player=owner, selected_object_ids=[man], attack_stance=NO_ATTACK
            )
    if done := DONE_BY_TRIGGER.get(way.name):
        done(scenario, person, player)
    colour = COLOURS[number - 1]
    _ = _line(scenario, f"{way.name} ({colour}): {way.what}", shown=True)
    _fell(scenario, way.name, ((person, mine), (player, his)), row)
    counts = new_trigger(scenario, f"{way.name}: how you see him")
    _ = counts.new_condition.timer(timer=SEEN_BY)
    _ = counts.new_condition.diplomacy_state(quantity=ALLY, source_player=person, target_player=player)
    said = _line(scenario, f"{way.name}: counts as your ally", shown=False)
    _ = counts.new_effect.activate_trigger(trigger_id=said.trigger_id)


def built() -> Scenario:
    """Make the map. Alliances are locked, as in the missions, and nothing of it is revealed."""
    still = script("still")
    seats = [
        Seat("Person", "HITTITE-CIV", human=True),
        *(Seat(way.name, "ASSYRIAN-CIV", script=still) for way in WAYS),
    ]
    scenario = for_rome(SIZE, seats)
    ground = [DEEP_WATER] * SIZE**2
    for number in range(len(WAYS)):
        row = _row(number)
        for x1, x2 in ((HOUSE_AT - 7, HOUSE_AT + 7), (MEETING - 5, MEETING + 7), (SIZE - 16, SIZE - 8)):
            for y in range(row - 5, row + 7):
                ground[y * SIZE + x1 : y * SIZE + x2 + 1] = [GRASS] * (x2 - x1 + 1)
    lay(scenario, ground, [1] * SIZE**2)
    for one in range(2, len(WAYS) + 2):
        for other in range(2, len(WAYS) + 2):
            if one != other:
                set_stance(scenario, one, other, NEUTRAL)
    _ = place(scenario, 1, TOWN_CENTER, Spot(SIZE - 12, _row(3)))
    for number, way in enumerate(WAYS, start=2):
        _built_row(scenario, number, way, _row(number - 2))
    scenario.option_manager.lock_teams = True
    return scenario


def save(folder: Path) -> Path:
    """Save the map. It never writes over a file.

    Raises:
        FileExistsError: the file is there already.
    """
    target = folder / "canticle-sight-ways.aoe2scenario"
    if target.exists():
        raise FileExistsError(f"{target} exists already. Remove it, or name another folder.")
    folder.mkdir(parents=True, exist_ok=True)
    saved(built(), target)
    return target
