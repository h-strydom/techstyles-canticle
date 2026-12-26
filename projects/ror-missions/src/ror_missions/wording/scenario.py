"""Puts the forms in every place of a scenario where a text can stand.

The panels and the objectives are there from the start. The texts of triggers come one after another, after the person
deletes the house START, so that whoever takes pictures has time for the panels first. Deleting WIN ends with the
victory text, and deleting LOSE with the text of defeat.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from ror_missions.wording import forms
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger
from scenarios.rome import Seat, Spot, place

SIZE = 72
TOWN_CENTER, HOUSE, VILLAGER = 109, 70, 83  # These have the same numbers in both games.
FIRST_STEP, BETWEEN, SHOWN = 3, 15, 13  # Seconds: of the game, of the game, and of the clock.
SET = 1
WINNER, OTHER = 1, 2

# What the other players are called. The person sees these in the list of scores and under Diplomacy.
NAMES = (
    "<RED>Red name",
    "<b>Bold</b> <i>slant</i>",
    "Ōkuni é \u2019 \u2013 大",
    "**stars** <BLUE>mid<DEFAULT>",
    "Two\nlines\\nname",
    forms.ruler(100, "name"),
)
# What the houses in the lower row are called. The person sees a name when he selects the house.
UNIT_NAMES = (
    "<RED>Red house<DEFAULT>",
    "<b>Bold</b> <i>slant</i> house",
    "Line one\nline two\\nthree",
    "Ōkuni é \u2019 \u2013 ★ 大 house",
    forms.ruler(150, "house"),
)
# The colour that a text starts with, in the trigger messages after the groups.
STARTS = ("RED", "BLUE", "YELLOW", "GREY")
SHORT = (
    "<BLUE>O1 objective that starts with blue",
    "O2 <RED>red<DEFAULT> <b>bold</b> <i>slant</i> in the middle",
    "+ O3 with a plus in front",
    "- O4 with a minus in front",
    "O5 line feed: before\nafter, backslash n: before\\nafter",
    "• O6 bullet **stars** <br> break",
    f"O7 {forms.LETTERS} \u2013 \u2019 ★",
    f"O8 variable <{forms.VARIABLE}> <Variable 0> <Food, 1>",
    forms.ruler(250, "O9"),
)


@dataclass(frozen=True)
class Panels:
    """The texts of the tabs under Objectives, and of the two ends."""

    instructions: str
    hints: str
    scouts: str
    history: str
    victory: str
    loss: str


def whole_sheets() -> Panels:
    """Give each place all forms, each with a first line that names it."""
    places = ("instructions", "hints", "scouts", "history", "victory", "loss")
    return Panels(*(f"== {name} ==\n{forms.sheet()}" for name in places))


def coloured_sheets() -> Panels:
    """Give each place a text that starts with a colour tag, and one very long line."""
    places = {
        "instructions": "RED",
        "hints": "BLUE",
        "scouts": "GREEN",
        "history": "YELLOW",
        "victory": "PURPLE",
        "loss": "ORANGE",
    }
    return Panels(
        *(f"{forms.coloured_first(colour, name)}\n{forms.ruler(4500, name)}" for name, colour in places.items())
    )


def seats(civilization: str, others: str) -> list[Seat]:
    """Make the person, and a player for each name. Give empty civilizations for AoE2 DE."""
    person = Seat("Person", civilization, human=True, food=1234, wood=1000, gold=1000, stone=1000)
    return [person, *(Seat(name, others, without_ai=True) for name in NAMES)]


def steps() -> list[tuple[str, str]]:
    """Give the trigger texts in their order, each with a short name."""
    groups = [(letter, forms.group(letter)) for letter in forms.GROUPS]
    starts = [(colour, forms.coloured_first(colour, "message")) for colour in STARTS]
    return [*groups, *starts, ("R", forms.ruler(600)), ("T", forms.tall(15))]


def _objectives(scenario: Scenario) -> None:
    """Show short objectives on the screen, and all forms in the tab of the objectives."""
    long = [forms.group(letter) for letter in forms.GROUPS]
    long += [forms.ruler(1000, "description"), forms.tall(20)]
    for number in range(max(len(SHORT), len(long))):
        line = new_trigger(scenario, f"objective {number + 1}")
        line.display_as_objective = True
        line.description_order = 100 - number
        if number < len(long):
            line.description = long[number]
        if number < len(SHORT):
            line.short_description = SHORT[number]
            line.display_on_screen = True
        _ = line.new_condition.timer(timer=FOREVER)
    header = new_trigger(scenario, "objective header")
    header.description = header.short_description = "<GREEN>H header <b>bold</b>\nsecond line"
    header.display_as_objective = header.display_on_screen = header.header = True
    header.description_order = 200
    _ = header.new_condition.timer(timer=FOREVER)


def _houses(scenario: Scenario) -> tuple[int, int, int]:
    """Build the person's town, name the houses, and return the numbers of START, WIN and LOSE."""
    _ = place(scenario, WINNER, TOWN_CENTER, Spot(20, 20))
    _ = place(scenario, WINNER, VILLAGER, Spot(24.5, 20.5))
    for number in range(2, len(NAMES) + 2):
        _ = place(scenario, number, HOUSE, Spot(10 + 7 * number, 60))
    named = new_trigger(scenario, "names")
    _ = named.new_condition.timer(timer=1)
    ends = [place(scenario, WINNER, HOUSE, Spot(x, 14)) for x in (14, 20, 26)]
    spots = [Spot(12 + 4 * number, 28) for number in range(len(UNIT_NAMES))]
    houses = [place(scenario, WINNER, HOUSE, spot) for spot in spots]
    for house, name in zip([*ends, *houses], ["START", "WIN", "LOSE", *UNIT_NAMES], strict=True):
        _ = named.new_effect.change_object_name(source_player=WINNER, selected_object_ids=[house], message=name)
    start, win, lose = ends
    return start, win, lose


def _say(trigger: Trigger, text: str, seconds: int = SHOWN) -> None:
    _ = trigger.new_effect.display_instructions(source_player=WINNER, display_time=seconds, message=text)


def _sequence(scenario: Scenario, start: int, texts: Sequence[tuple[str, str]]) -> None:
    """Show each text as a message and in the chat, one after another, once START is gone."""
    begin = new_trigger(scenario, "START is gone")
    _ = begin.new_condition.destroy_object(unit_object=start)
    _ = begin.new_effect.display_timer(
        display_time=len(texts) * BETWEEN + FIRST_STEP,
        time_unit=1,
        timer=0,
        message=f"<RED>D timer <b>bold</b> é <{forms.VARIABLE}> %d left",
    )
    for number, (name, text) in enumerate(texts):
        step = new_trigger(scenario, f"step {number + 1} {name}")
        step.enabled = False
        _ = step.new_condition.timer(timer=FIRST_STEP + number * BETWEEN)
        headed = f"{text}\n== step {number + 1} of {len(texts)}: {name} =="
        _say(step, headed)
        _ = step.new_effect.send_chat(source_player=WINNER, message=headed)
        _ = begin.new_effect.activate_trigger(trigger_id=step.trigger_id)


def fill(scenario: Scenario, panels: Panels) -> None:
    """Put all texts into a scenario that has the players of `seats`."""
    told = scenario.message_manager
    told.instructions, told.hints, told.scouts = panels.instructions, panels.hints, panels.scouts
    told.history, told.victory, told.loss = panels.history, panels.victory, panels.loss
    _ = scenario.trigger_manager.add_variable(forms.VARIABLE, 0)
    value = new_trigger(scenario, "the variable")
    _ = value.new_condition.timer(timer=1)
    _ = value.new_effect.change_variable(quantity=forms.VARIABLE_VALUE, operation=SET, variable=0)
    _objectives(scenario)
    start, win, lose = _houses(scenario)
    greeting = new_trigger(scenario, "how to go on")
    _ = greeting.new_condition.timer(timer=2)
    _say(greeting, "Read the tabs under Objectives first. Then select the house START and press Delete.", 60)
    _sequence(scenario, start, steps())
    for thing, player, what in ((win, WINNER, "WIN"), (lose, OTHER, "LOSE")):
        over = new_trigger(scenario, f"{what} is gone")
        _ = over.new_condition.destroy_object(unit_object=thing)
        _ = over.new_effect.declare_victory(source_player=player, enabled=1)
