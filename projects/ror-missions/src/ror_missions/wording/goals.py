"""Makes the test of the forms of objectives, as a scenario for Return of Rome and one for AoE2 DE.

EXP-20261227-01 says what to do with them. Each objective begins with its letter, after its mark, so that a picture
says by itself which form did what. The person builds and deletes Houses, so that a goal is met and undone, and walks
to a heap of rubble, which stands for a Discovery.
"""

from collections.abc import Callable
from pathlib import Path

from ror_missions.layout import ENDING, outside_repositories
from scenarios.library import FOREVER, Scenario, Trigger, blank, new_trigger, saved
from scenarios.rome import Seat, Spot, for_rome, place, set_up

NAMES = ("canticle-objectives-ror", "canticle-objectives-aoe2")
SIZE = 72
PERSON, HOUSE, VILLAGER, TOWN_CENTER, RUBBLE = 1, 70, 83, 109, 1483
WOOD, ADD, SUBTRACT = 1, 2, 3  # The number of the stock, and the operations on a variable.
SET, FINISHED = 1, 2
HOUSES, WOOD_NOW, STEPS = 0, 1, 3  # Two variables, and the houses that are counted.
NEAR = {"area_x1": 38, "area_y1": 18, "area_x2": 42, "area_y2": 22}  # Around the heap, which stands at (40, 20).


def _line(scenario: Scenario, text: str, order: int) -> Trigger:
    line = new_trigger(scenario, text)
    line.description = line.short_description = text
    line.display_as_objective = line.display_on_screen = True
    line.description_order = order
    return line


def _waits(line: Trigger) -> Trigger:
    _ = line.new_condition.timer(timer=FOREVER)
    return line


def _forms(scenario: Scenario) -> None:
    """Show the marks, the header, the flags and what is done or switched off."""
    _waits(_line(scenario, "H header", 100)).header = True
    for order, text in enumerate(("+ A plus", "- B minus", "C no mark"), start=1):
        _ = _waits(_line(scenario, text, 100 - order))
    _waits(_line(scenario, "+ D in the panel only", 96)).display_on_screen = False
    done = _line(scenario, "+ E done after 15 seconds", 95)
    _ = done.new_condition.timer(timer=15)
    _waits(_line(scenario, "+ F switched off", 94)).enabled = False
    muted = _waits(_line(scenario, "+ G muted", 93))
    muted.mute_objectives = True


def _houses(trigger: Trigger, amount: int, *, fewer: bool = False) -> None:
    _ = trigger.new_condition.objects_in_area(
        quantity=amount,
        object_list=HOUSE,
        source_player=PERSON,
        object_state=FINISHED,
        inverted=int(fewer),
        area_x1=0,
        area_y1=0,
        area_x2=SIZE - 1,
        area_y2=SIZE - 1,
    )


def _pair(scenario: Scenario, says: str, amount: int, up: Callable[[Trigger], object]) -> tuple[Trigger, Trigger]:
    """Make the trigger for `amount` Houses and the one for fewer, each switching the other on."""
    more = new_trigger(scenario, f"{says} {amount}")
    less = new_trigger(scenario, f"{says} fewer than {amount}")
    less.enabled = False
    _houses(more, amount)
    _houses(less, amount, fewer=True)
    _ = up(more)
    _ = more.new_effect.activate_trigger(trigger_id=less.trigger_id)
    _ = less.new_effect.activate_trigger(trigger_id=more.trigger_id)
    return more, less


def _undone(scenario: Scenario) -> None:
    """A goal that is met and can be undone: two Houses."""
    line = _line(scenario, "+ I two Houses", 92)
    _houses(line, 2)
    watcher = new_trigger(scenario, "I undone")
    watcher.enabled = False
    _houses(watcher, 2, fewer=True)
    _ = line.new_effect.activate_trigger(trigger_id=watcher.trigger_id)
    _ = watcher.new_effect.activate_trigger(trigger_id=line.trigger_id)


def _counters(scenario: Scenario) -> None:
    """Count in three ways: a variable by steps, a variable set from a stock, and a line for each step."""
    _ = scenario.trigger_manager.add_variable("Houses", HOUSES)
    _ = scenario.trigger_manager.add_variable("Wood", WOOD_NOW)
    _ = _waits(_line(scenario, "+ J Houses: <Houses> of 3", 91))
    _ = _waits(_line(scenario, "+ K Wood: <Wood> of 1000", 90))
    for amount in range(1, STEPS + 1):
        more, less = _pair(scenario, "J counts", amount, lambda _: None)
        _ = more.new_effect.change_variable(quantity=1, operation=ADD, variable=HOUSES)
        _ = less.new_effect.change_variable(quantity=1, operation=SUBTRACT, variable=HOUSES)
    read = new_trigger(scenario, "K reads the stock")
    read.looping = True
    _ = read.new_condition.timer(timer=2)
    _ = read.new_effect.modify_variable_by_resource(
        tribute_list=WOOD, source_player=PERSON, operation=SET, variable=WOOD_NOW
    )
    lines = [_waits(_line(scenario, f"- L {amount} of 3 Houses", 89)) for amount in range(STEPS + 1)]
    for line in lines[1:]:
        line.enabled = False
    for amount in range(1, STEPS + 1):
        more, less = _pair(scenario, "L shows", amount, lambda _: None)
        for trigger, shown in ((more, amount), (less, amount - 1)):
            _ = trigger.new_effect.activate_trigger(trigger_id=lines[shown].trigger_id)
            for other, line in enumerate(lines):
                if other != shown:
                    _ = trigger.new_effect.deactivate_trigger(trigger_id=line.trigger_id)


def _discovery(scenario: Scenario, heap: int) -> None:
    found = new_trigger(scenario, "the heap is found")
    _ = found.new_condition.objects_in_area(quantity=1, source_player=PERSON, **NEAR)
    _ = found.new_effect.display_instructions(
        source_player=PERSON, display_time=15, message="Discovery found: <Houses> Houses stand."
    )
    _ = found.new_effect.remove_object(source_player=0, selected_object_ids=[heap])


def _fill(scenario: Scenario) -> None:
    _ = place(scenario, PERSON, TOWN_CENTER, Spot(20, 20))
    _ = place(scenario, PERSON, HOUSE, Spot(14, 20))
    for x in (24.5, 25.5, 26.5):
        _ = place(scenario, PERSON, VILLAGER, Spot(x, 22.5))
    heap = place(scenario, 0, RUBBLE, Spot(40.5, 20.5))
    _forms(scenario)
    _undone(scenario)
    _counters(scenario)
    _discovery(scenario, heap)


def _seats(civilization: str, other: str) -> list[Seat]:
    person = Seat("Person", civilization, human=True, food=1000, wood=900, gold=500, stone=500)
    return [person, Seat("Other", other, without_ai=True)]


def make(folder: Path) -> list[Path]:
    """Save both scenarios in a folder, and return them.

    Raises:
        FileExistsError: the test is there already.
        UnreadableError: the folder lies in a repository.
    """
    folder = folder.resolve()
    outside_repositories(folder / NAMES[0], "The test is a scenario")
    targets = [folder / f"{name}{ENDING}" for name in NAMES]
    for target in targets:
        if target.exists():
            raise FileExistsError(f"{target} exists already.")
    folder.mkdir(parents=True, exist_ok=True)
    rome = for_rome(SIZE, _seats("HITTITE-CIV", "ASSYRIAN-CIV"))
    aoe2 = blank()
    set_up(aoe2, SIZE, _seats("", ""))
    for scenario, target in zip((rome, aoe2), targets, strict=True):
        _fill(scenario)
        saved(scenario, target)
    return targets
