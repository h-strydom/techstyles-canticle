"""The map with locked alliances, as the missions have them. The lock is for a whole map, so these share one.

Look as well in the window for diplomacy: no stance can be changed there, and something can still be sent.
"""

from collections.abc import Callable

from ror_missions import unshared
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import ALLY, NEUTRAL, PERSON, Entry, Part, ours
from ror_missions.tribute import SENT_TO
from scenarios.rome import set_stance

HOUSE, VILLAGER, MARKET = 70, 83, 84
SENT = 100

BOUND, PAYEE, APART, OPEN = ours("Bound"), ours("Payee"), ours("Apart"), ours("Open")


def _allied(cell: Cell, part: Part) -> tuple[int, int]:
    """Make somebody the person's ally."""
    person, number = cell.number(PERSON), cell.number(part)
    for one, other in ((person, number), (number, person)):
        set_stance(cell.scenario, one, other, ALLY)
    return person, number


def stance_by_trigger(cell: Cell) -> None:
    person, number = _allied(cell, BOUND)
    _ = cell.put(BOUND, VILLAGER, (3, 3))
    change = cell.at(10, "you make him neutral")
    _ = change.new_effect.change_diplomacy(diplomacy=NEUTRAL, source_player=person, target_player=number)
    cell.must(
        "he is neutral",
        Window(10, 30),
        lambda trigger: trigger.new_condition.diplomacy_state(
            quantity=NEUTRAL, source_player=person, target_player=number
        ),
    )


def tribute_by_hand(cell: Cell) -> None:
    person, number = _allied(cell, PAYEE)
    _ = cell.put(PAYEE, VILLAGER, (3, 3))
    _ = cell.put(PERSON, MARKET, (6, 6))  # Without one you cannot send.
    ask = cell.at(2, "asks for food")
    _ = ask.new_effect.display_instructions(
        source_player=person, display_time=60, message=f"Send {SENT} food to Payee by hand, within 5 minutes."
    )
    cell.must(
        f"{SENT} food reached him",
        Window(5, 300),
        lambda trigger: trigger.new_condition.accumulate_attribute(
            quantity=SENT, attribute=SENT_TO + number, source_player=person
        ),
    )


def shared_sight(cell: Cell) -> None:
    """Both are your allies. Only Apart is kept from sharing sight, so Open shows what an ally does without it."""
    for part, x in ((APART, 3), (OPEN, 36)):
        person, number = _allied(cell, part)
        _ = cell.put(part, HOUSE, (x, 3))
        _ = cell.put(part, VILLAGER, (x, 6))
        if part == APART:
            unshared.part(cell.scenario, person, number)
    ask = cell.at(2, "look at the minimap")
    _ = ask.new_effect.display_instructions(
        source_player=cell.number(PERSON),
        display_time=60,
        message="Shared sight: which House do you see on the minimap, that of Apart or of Open? Take a picture.",
    )
    apart = cell.number(APART)
    cell.must(
        "Apart is still your ally",
        Window(10, 30),
        lambda trigger: trigger.new_condition.diplomacy_state(
            quantity=ALLY, source_player=cell.number(PERSON), target_player=apart
        ),
    )


def _entry(
    name: str, claim: str, size: tuple[int, int], parts: tuple[Part, ...], build: Callable[[Cell], None]
) -> Entry:
    return Entry(name, claim, size, (PERSON, *parts), build, locked=True)


LOCKED = (
    _entry(
        "locked, stance by trigger", "A trigger changes a stance on a locked map.", (8, 8), (BOUND,), stance_by_trigger
    ),
    _entry("locked, tribute by hand", "You can send to an ally on a locked map.", (8, 8), (PAYEE,), tribute_by_hand),
    _entry("locked, shared sight", "Parting the sight keeps the alliance.", (40, 10), (APART, OPEN), shared_sight),
)
