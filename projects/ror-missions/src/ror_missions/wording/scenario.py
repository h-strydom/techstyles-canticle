"""Puts the forms in every place of a scenario where a text can stand.

There are three kinds of scenario (forms.py): clean, colour first, and risky. The panels and the objectives are there
from the start. The texts of triggers come one after another, after the person deletes the Barracks, so that whoever
takes pictures has time for the panels first. Deleting the Stable ends with the victory text, and deleting the Market
with the text of defeat.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from ror_missions.wording import forms
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger
from scenarios.rome import Seat, Spot, place

SIZE = 72
TOWN_CENTER, HOUSE, VILLAGER = 109, 70, 83  # These have the same numbers in both games.
START, WIN, LOSE = 12, 101, 84  # Barracks, Stable and Market: seen apart without their names.
# Seconds: of the game until the first step and between steps, and of the clock that a message stays. At speed 1.7 the
# gap is almost 12 seconds of the clock, so a message is gone before the next one.
FIRST_STEP, BETWEEN, SHOWN = 3, 20, 8
SET = 1
WINNER, OTHER = 1, 2
MID = "<BLUE>blue<DEFAULT> <b>bold</b> <i>slant</i>"


@dataclass(frozen=True)
class Panels:
    """The texts of the tabs under Objectives, and of the two ends."""

    instructions: str
    hints: str
    scouts: str
    history: str
    victory: str
    loss: str


@dataclass(frozen=True)
class Kind:
    """What one scenario holds. Objectives are pairs of the text in the tab and the short one on the screen."""

    panels: Panels
    objectives: tuple[tuple[str, str], ...]
    messages: tuple[tuple[str, str], ...]  # A short name of the step, and its text.
    timers: tuple[str, ...]
    players: tuple[str, ...]  # What the other players are called.
    houses: tuple[str, ...]  # What the houses are called.


PLAYERS = (
    "<RED>N1 starts red",
    f"N2 {MID}",
    "N3 line\nfeed \\n two",
    f"+ N4 plus <{forms.VARIABLE}> ō é",
    "- N5 minus Ж 大",
    forms.ruler(100, "N6"),
)
HOUSES = (
    "<RED>H1 starts red",
    f"H2 {MID}",
    "H3 line\nfeed \\n two",
    f"+ H4 plus <{forms.VARIABLE}> ō é",
    "- H5 minus Ж 大",
    forms.ruler(150, "H6"),
)
_PLACES = ("instructions", "hints", "scouts", "history", "victory", "loss")


def clean() -> Kind:
    """Closed tags that the game's own texts use."""
    letters = f"<{forms.VARIABLE}> ō é Ж 大"
    shorts = (
        f"O1 {MID}",
        "O2 line\nfeed \\n two",
        f"+ O3 plus {letters}",
        "- O4 minus",
        forms.ruler(200, "O5"),
    )
    longs = [forms.group(letter) for letter in forms.CLEAN]
    longs += [forms.ruler(1000, "description"), forms.tall(20)]
    longs += ["+ P1 an objective in the tab that starts with a plus", "- P2 one that starts with a minus"]
    groups = [(letter, forms.group(letter)) for letter in forms.CLEAN]
    return Kind(
        Panels(*(f"== {name} ==\n{forms.clean_sheet()}" for name in _PLACES)),
        tuple((long, shorts[number] if number < len(shorts) else "") for number, long in enumerate(longs)),
        (*groups, ("R", forms.ruler(600)), ("T", forms.tall(15))),
        (
            f"D1 {MID} %d",
            "D2 line\nfeed \\n two %d",
            f"+ D3 plus {letters} %d",
            "- D4 minus %d",
            forms.ruler(100, "D5") + " %d",
        ),
        PLAYERS,
        HOUSES,
    )


def coloured() -> Kind:
    """Every text starts with a colour tag."""
    colours = ("RED", "BLUE", "GREEN", "YELLOW", "PURPLE", "ORANGE")
    panels = Panels(
        *(
            f"{forms.coloured_first(colour, name)}\n{forms.ruler(4500, name)}"
            for name, colour in zip(_PLACES, colours, strict=True)
        )
    )
    return Kind(
        panels,
        (
            (forms.coloured_first("YELLOW", "objective in the tab"), "<BLUE>O1 starts blue"),
            (forms.coloured_first("GREY", "second objective"), "<RED>O2 starts red\nsecond line"),
        ),
        tuple((colour, forms.coloured_first(colour, "message")) for colour in ("RED", "BLUE", "YELLOW", "GREY")),
        ("<RED>D1 starts red %d", "<AQUA>D2 starts aqua %d"),
        PLAYERS,
        HOUSES,
    )


def risky() -> Kind:
    """Invented forms and tags that are not closed."""
    odd = "**stars** <u>under</u> <cost> <canticle> ★ <b>open"
    return Kind(
        Panels(*(f"== {name} ==\n{forms.risky_sheet()}" for name in _PLACES)),
        tuple((forms.group(letter), f"{letter} {odd}") for letter in forms.RISKY),
        tuple((letter, forms.group(letter)) for letter in forms.RISKY),
        (f"D {odd} %d",),
        ("**N1** <u>x</u>", "N2 ★ \ue000", "N3 <cost> <canticle>", "N4 <b>open"),
        ("**H1** <u>x</u>", "H2 ★ \ue000", "H3 <cost> <canticle>", "H4 <b>open"),
    )


def seats(kind: Kind, civilization: str, others: str) -> list[Seat]:
    """Make the person, and a player for each name. Give empty civilizations for AoE2 DE."""
    person = Seat("Person", civilization, human=True, food=1234, wood=1000, gold=1000, stone=1000)
    return [person, *(Seat(name, others, without_ai=True) for name in kind.players)]


def _objectives(scenario: Scenario, objectives: Sequence[tuple[str, str]]) -> None:
    """Show short objectives on the screen, and the long ones in the tab of the objectives."""
    for number, (long, short) in enumerate(objectives, start=1):
        line = new_trigger(scenario, f"objective {number}")
        line.display_as_objective = True
        line.description_order = 100 - number
        line.description = long
        line.short_description = short
        line.display_on_screen = bool(short)
        _ = line.new_condition.timer(timer=FOREVER)
    header = new_trigger(scenario, "objective header")
    header.description = header.short_description = "H header <GREEN>green<DEFAULT>"
    header.display_as_objective = header.display_on_screen = header.header = True
    header.description_order = 200
    _ = header.new_condition.timer(timer=FOREVER)


def _town(scenario: Scenario, kind: Kind) -> tuple[int, int, int]:
    """Build the person's town, name the houses, and return the numbers of the three buildings that are deleted."""
    _ = place(scenario, WINNER, TOWN_CENTER, Spot(20, 20))
    _ = place(scenario, WINNER, VILLAGER, Spot(24.5, 20.5))
    for number in range(2, len(kind.players) + 2):
        _ = place(scenario, number, HOUSE, Spot(10 + 7 * number, 60))
    start, win, lose = (
        place(scenario, WINNER, building, Spot(x, 12)) for building, x in ((START, 13), (WIN, 20), (LOSE, 27))
    )
    named = new_trigger(scenario, "names")
    _ = named.new_condition.timer(timer=1)
    for number, name in enumerate(kind.houses):
        house = place(scenario, WINNER, HOUSE, Spot(12 + 4 * number, 28))
        _ = named.new_effect.change_object_name(source_player=WINNER, selected_object_ids=[house], message=name)
    return start, win, lose


def _sequence(scenario: Scenario, start: int, kind: Kind) -> None:
    """Show each text as a message and in the chat, one after another, once the Barracks is gone."""
    begin = new_trigger(scenario, "the Barracks is gone")
    _ = begin.new_condition.destroy_object(unit_object=start)
    for number, text in enumerate(kind.timers):
        _ = begin.new_effect.display_timer(
            display_time=len(kind.messages) * BETWEEN + FIRST_STEP, time_unit=1, timer=number, message=text
        )
    for number, (name, text) in enumerate(kind.messages):
        step = new_trigger(scenario, f"step {number + 1} {name}")
        step.enabled = False
        _ = step.new_condition.timer(timer=FIRST_STEP + number * BETWEEN)
        numbered = _numbered(number + 1, text)
        _ = step.new_effect.display_instructions(source_player=WINNER, display_time=SHOWN, message=numbered)
        _ = step.new_effect.send_chat(source_player=WINNER, message=numbered)
        _ = begin.new_effect.activate_trigger(trigger_id=step.trigger_id)


def _numbered(number: int, text: str) -> str:
    """Put the number of the step first, but behind a tag that the text starts with."""
    tag, end, rest = text.partition(">") if text.startswith("<") else ("", "", text)
    return f"{tag}{end}{number:02} {rest}"


def fill(scenario: Scenario, kind: Kind) -> None:
    """Put all texts into a scenario that has the players of `seats`."""
    told, panels = scenario.message_manager, kind.panels
    told.instructions, told.hints, told.scouts = panels.instructions, panels.hints, panels.scouts
    told.history, told.victory, told.loss = panels.history, panels.victory, panels.loss
    _ = scenario.trigger_manager.add_variable(forms.VARIABLE, 0)
    value = new_trigger(scenario, "the variable")
    _ = value.new_condition.timer(timer=1)
    _ = value.new_effect.change_variable(quantity=forms.VARIABLE_VALUE, operation=SET, variable=0)
    _objectives(scenario, kind.objectives)
    start, win, lose = _town(scenario, kind)
    greeting: Trigger = new_trigger(scenario, "how to go on")
    _ = greeting.new_condition.timer(timer=2)
    _ = greeting.new_effect.display_instructions(
        source_player=WINNER,
        display_time=20,
        message="Read the tabs under Objectives first. Then delete the Barracks for the messages.",
    )
    _sequence(scenario, start, kind)
    for thing, player, what in ((win, WINNER, "Stable"), (lose, OTHER, "Market")):
        over = new_trigger(scenario, f"the {what} is gone")
        _ = over.new_condition.destroy_object(unit_object=thing)
        _ = over.new_effect.declare_victory(source_player=player, enabled=1)
