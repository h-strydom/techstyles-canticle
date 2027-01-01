"""Writes one objective for each goal of a mission, which the game ticks, with a counter where things are counted.

objectives.json names for each mission the goals among the lines of its text, what the game must see for each, and
the points below the goals that are no goals. Those go to the top of the hints. The lines are counted as `goal_lines`
gives them, and conditions and players as the original has them, from 0.

A goal that can be undone, such as an Artifact that is taken back, has a watcher for each thing that can stop being
true. The watcher switches the objective on again, so that it waits anew. Whether the game then takes its tick away
has not been seen in the game (EXP-20261227-01).
"""

import json
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from functools import cache
from importlib.resources import files
from typing import NotRequired, TypedDict, cast

from ror_missions.ending import EQUAL, Reader, first_of
from ror_missions.goals import label, you
from ror_missions.opposite import turn_around
from ror_missions.originals import Condition, Original
from ror_missions.signals import builds_wonder, keep_begun, keep_had
from scenarios.library import FOREVER, Scenario, Trigger, new_trigger

NEEDED, NOT_NEEDED = "+ ", "- "  # The marks of an objective at its start (texts.md, rule 4).
ADD, SUBTRACT, AT_LEAST = 2, 3, 4  # Operations on a variable, and a comparison.
MOST_STEPS = 12  # So many steps at most count one amount: a larger one is counted by tenths.
ORDER = 100  # The first objective has the highest number.
# The conditions of the game that can stop being true: capture, bring, own, count, stock.
CAN_BE_UNDONE = frozenset({1, 2, 3, 4, 5, 7, 8})
VARIABLE_VALUE = 22  # The condition that looks at a variable.

# Each entry is a thing that is true or not. It holds in any of its forms.
type Step = Callable[[Trigger], object]


@dataclass(frozen=True)
class Part:
    forms: tuple[Step, ...]
    weight: int = 1  # So much it counts while it is true.


_Goal = TypedDict(
    "_Goal",
    {
        "line": int,
        "conditions": NotRequired[list[int]],
        "counted": NotRequired[list[int]],  # Those of the conditions that the counter counts.
        "count": NotRequired[list[str]],  # One name: one counter over them.
        "each": NotRequired[list[str | None]],  # A counter for each condition.
        "fallen": NotRequired[list[int]],
        # A line for each of the kinds that must go, named here. What was gone once stays counted, and all of them win.
        "each gone": NotRequired[list[str]],
        "or no wonders": NotRequired[bool],  # Of those who are to fall: it is also met while none of them has one.
        "owns": NotRequired[str],
        "kinds": NotRequired[list[str]],
        "at least": NotRequired[int],
        "holds": NotRequired[int],
        "says": NotRequired[str],  # What is done, with {} for each counter: the number stands first (the owner).
        "screen": NotRequired[str],  # Shorter words, when those of the original are too long for the screen.
        "full": NotRequired[str],  # What the full list says beside the line and the words of the original.
        "keep": NotRequired[bool],  # Not to lose it is the goal. It is never ticked.
        "mark": NotRequired[str],
    },
)


class _Counter(TypedDict):
    label: str
    conditions: list[int]
    says: str


class Mission(TypedDict):
    goals: list[_Goal]
    header: NotRequired[int]
    counter: NotRequired[_Counter]  # Under the header.
    hints: NotRequired[list[int]]


@cache
def table() -> dict[str, Mission]:
    content = files("ror_missions").joinpath("objectives.json").read_text(encoding="utf-8")
    return cast("dict[str, Mission]", json.loads(content))


def goal_lines(text: str) -> list[str]:
    """Give the lines of the goals in the text that opens a mission: the line that names them, and the points below."""
    first, *below = [line.strip() for line in text.partition("Objective")[2].partition(":")[2].splitlines()] or [""]
    lines = [first] if first else []
    for line in below:
        if line and not line.startswith("•"):
            break
        lines += [line] if line else []
    return lines


def _words(line: str) -> str:
    return line.removeprefix("•").strip()


def short(line: str) -> str:
    """Give the form for the screen: without what stands in brackets, and without the words that lead on to points."""
    return re.sub(r" \([^)]*\)", "", _words(line).removesuffix(" To do this you must:"))


def _entry(mission: str, lines: list[str]) -> Mission | None:
    """Give what the table says of a mission, when its text has the lines that the table names."""
    if (known := table().get(mission)) is None:
        return None
    named = [goal["line"] for goal in known["goals"]] + known.get("hints", [])
    return known if max(named) < len(lines) else None


def points(mission: str, text: str) -> list[str]:
    """Give the points that are no goals and belong into the hints."""
    lines = goal_lines(text)
    known = _entry(mission, lines)
    return [lines[number] for number in known.get("hints", [])] if known else []


class _Writer:
    def __init__(self, scenario: Scenario, reader: Reader, original: Original, mission: str) -> None:
        self.mission: str = mission
        self.scenario: Scenario = scenario
        self.reader: Reader = reader
        self.original: Original = original
        self.person: int = you(original).number
        self.conditions: list[Condition] = list(dict.fromkeys(you(original).conditions))
        self.order: int = ORDER

    def part(self, condition: Condition, weight: int = 1) -> Part:
        goal = self.reader.goal(you(self.original), condition)
        return Part(goal.steps, weight)

    def counted(self, condition: Condition) -> list[Part]:
        """Split an amount into steps, so that a counter can follow it up and down."""
        amounts = {"have": condition.amount, "create": condition.number, "create in an area": condition.number}
        amount = amounts.get(condition.kind, 1)
        if amount <= 1:
            return [self.part(condition)]
        step = 1 if amount <= MOST_STEPS else amount // 10
        name = "amount" if condition.kind == "have" else "number"
        return [self.part(replace(condition, **{name: at}), step) for at in range(step, amount + 1, step)]

    def variable(self, name: str) -> int:
        number = self.reader.variable()
        _ = self.scenario.trigger_manager.add_variable(name, number)
        return number

    def begun(self, number: int) -> int:
        """Give the variable that is 1 while the Wonder of a player is begun and not lost."""
        variable = self.variable(f"Wonder of player {number} begun")
        keep_begun(self.scenario, number, variable)
        return variable

    def had(self, number: int) -> int:
        """Give the variable that is 1 once a player has begun his Wonder, or is gone."""
        variable = self.variable(f"Wonder of player {number} had")
        keep_had(self.scenario, number, variable)
        return variable

    def follow(self, part: Part, variable: int, says: str) -> None:
        """Add the weight of a part to a variable while it is true, and take it away when it is true no more."""
        ons: list[Trigger] = []
        offs: list[list[Trigger]] = []
        for form in part.forms:
            on = new_trigger(self.scenario, f"{says}: is so")
            _ = form(on)
            _ = on.new_effect.change_variable(quantity=part.weight, operation=ADD, variable=variable)
            ons.append(on)
            offs.append(self.watchers(form, f"{says}: is so no more"))
        for on, watched in zip(ons, offs, strict=True):
            if watched:  # One form counts at a time, until it is true no more.
                self.switch(on, off=[other for other in ons if other is not on])
            for off in watched:
                self.switch(on, to=[off])
                _ = off.new_effect.change_variable(quantity=part.weight, operation=SUBTRACT, variable=variable)
                self.switch(off, to=ons, off=[other for other in watched if other is not off])

    def switch(self, trigger: Trigger, *, to: Sequence[Trigger] = (), off: Sequence[Trigger] = ()) -> None:
        """Let a trigger switch others on and off."""
        for other in off:
            _ = trigger.new_effect.deactivate_trigger(trigger_id=other.trigger_id)
        for other in to:
            _ = trigger.new_effect.activate_trigger(trigger_id=other.trigger_id)

    def watchers(self, step: Step, says: str) -> list[Trigger]:
        """Make a trigger, not switched on yet, for each condition of a step that can stop being true."""
        made: list[Trigger] = []
        probe = new_trigger(self.scenario, says)
        _ = step(probe)
        kinds = [condition.condition_type for condition in probe.conditions]
        self.scenario.trigger_manager.remove_trigger(probe.trigger_id)
        for place, kind in enumerate(kinds):
            # "None is begun" stops being so as well. A counter that only grows never does.
            none_begun = kind == VARIABLE_VALUE and probe.conditions[place].comparison == EQUAL
            if kind in CAN_BE_UNDONE or none_begun:
                watcher = new_trigger(self.scenario, says)
                _ = step(watcher)
                for other in reversed(range(len(kinds))):
                    if other != place:
                        watcher.remove_condition(condition_index=other)
                turn_around(watcher)
                watcher.enabled = False
                made.append(watcher)
        return made

    def line(self, says: str, shown: str, *, header: bool = False) -> Trigger:
        made = new_trigger(self.scenario, f"objective: {shown}")
        made.description, made.short_description = says, shown
        made.display_as_objective = made.display_on_screen = True
        made.header = header
        made.description_order = self.order
        self.order -= 1
        return made

    def tick(self, made: Trigger, parts: list[Part], needed: int) -> None:
        """Let the objective be done when its parts are, and undone when they stop being so."""
        plain = all(len(part.forms) == 1 for part in parts) and needed == len(parts)
        if plain:
            watched: list[Trigger] = []
            for part in parts:
                _ = part.forms[0](made)
                watched += self.watchers(part.forms[0], f"{made.name}: undone")
        else:
            variable = self.variable(f"met {self.order}")
            for part in parts:
                self.follow(replace(part, weight=1), variable, made.name)
            _ = made.new_condition.variable_value(quantity=needed, variable=variable, comparison=AT_LEAST)
            watched = []
            if any(self.can_be_undone(part) for part in parts):
                lost = new_trigger(self.scenario, f"{made.name}: undone")
                _ = lost.new_condition.variable_value(
                    quantity=needed, variable=variable, comparison=AT_LEAST, inverted=1
                )
                lost.enabled = False
                watched = [lost]
        self.switch(made, to=watched)
        for watcher in watched:
            self.switch(watcher, to=[made], off=[other for other in watched if other is not watcher])

    def can_be_undone(self, part: Part) -> bool:
        watched = [watcher for form in part.forms for watcher in self.watchers(form, "probe")]
        for watcher in reversed(watched):
            self.scenario.trigger_manager.remove_trigger(watcher.trigger_id)
        return bool(watched)

    def counter(self, name: str, conditions: list[Condition], fallen: list[int]) -> str:
        """Keep a variable that says how far things are, and give the words that show it."""
        only = conditions[0] if len(conditions) == 1 else None
        if only and only.kind == "have" and only.number in self.reader.found:
            _ = self.scenario.trigger_manager.add_variable(name, self.reader.found[only.number])
            return f"<{name}>/{only.amount}"
        parts = [part for condition in conditions for part in self.counted(condition)]
        parts += [Part((self.reader.beaten(number),)) for number in fallen]
        variable = self.variable(name)
        for part in parts:
            self.follow(part, variable, f"{name} counted")
        return f"<{name}>/{sum(part.weight for part in parts)}"

    def gone(self, condition: Condition, says: str) -> tuple[int, int]:
        """Count for good what a player has lost of a kind, and give the variable and how many there are.

        All buildings of a player have one id at a time, so each id is looked at by itself, beside none of the others.
        """
        owner = self.original.players[condition.player - 1]
        there = sum(thing.kind == condition.object_kind for thing in owner.objects)
        forms = first_of(condition.object_kind)
        variable = self.variable(says)
        for left in reversed(range(there)):
            counting: list[Trigger] = []
            for form in forms if left else forms[:1]:  # For none left, all ids ask the same.
                once = new_trigger(self.scenario, f"{says}: {left} of {there} left")
                for other in forms:
                    _ = once.new_condition.own_fewer_objects(
                        quantity=left if other == form else 0, object_list=other, source_player=condition.player
                    )
                _ = once.new_effect.change_variable(quantity=1, operation=ADD, variable=variable)
                counting.append(once)
            for once in counting:
                self.switch(once, off=[other for other in counting if other is not once])
        return variable, there

    def each_gone(self, goal: _Goal, line: str) -> None:
        """Add a header that says which kinds must go, a line for each, and the victory once all are gone."""
        kinds = goal.get("each gone", [])
        says = "\n".join([goal.get("says", ""), _words(line), goal.get("full", "")])
        _ = self.line(says, goal.get("says", ""), header=True).new_condition.timer(timer=FOREVER)
        counted: list[tuple[int, int]] = []
        for number, kind in zip(goal.get("conditions", []), kinds, strict=True):
            variable_name = f"{kind} destroyed"
            variable, there = self.gone(self.conditions[number], variable_name)
            shown = f"{NEEDED}<{variable_name}>/{there} {kind} destroyed"
            made = self.line(shown, shown)
            _ = made.new_condition.variable_value(quantity=there, variable=variable, comparison=AT_LEAST)
            counted.append((variable, there))
        won = new_trigger(self.scenario, f"{label(you(self.original))} wins: all {len(kinds)} kinds are gone")
        for variable, there in counted:
            _ = won.new_condition.variable_value(quantity=there, variable=variable, comparison=AT_LEAST)
        _ = won.new_effect.declare_victory(source_player=self.person, enabled=1)

    def goal(self, goal: _Goal) -> tuple[list[Part], int, list[str]]:
        """Give what the game must see for a goal, how much of it, and its counters."""
        conditions = [self.conditions[number] for number in goal.get("conditions", [])]
        fallen = goal.get("fallen", [])
        parts = [self.part(condition) for condition in conditions]
        parts += [Part((self.reader.beaten(number),)) for number in fallen]
        counted = [self.conditions[number] for number in goal.get("counted", goal.get("conditions", []))]
        counters = [self.counter(name, counted, fallen) for name in goal.get("count", [])]
        counters += [
            self.counter(name, [condition], [])
            for name, condition in zip(goal.get("each", []), conditions, strict=False)
            if name
        ]
        if goal.get("or no wonders"):
            builders = [number for number in fallen if builds_wonder(self.mission, number)]
            begun = [self.begun(number) for number in builders]
            had = [self.had(number) for number in builders]
            parts = [Part((self.reader.all_beaten(fallen), self.reader.no_wonder(fallen, begun, had)))]
        if "holds" in goal:
            parts = [Part((self.reader.holds(self.conditions[goal["holds"]].moved),))]
        if "owns" in goal:
            parts = [Part(self.reader.owns(goal["owns"]))]
        if "kinds" in goal:
            parts = [Part(self.reader.owns(kind)) for kind in goal["kinds"]]
            variable = self.variable("Buildings")
            for part in parts:
                self.follow(part, variable, "Buildings counted")
            counters = [f"<Buildings>/{goal.get('at least', len(parts))}"]
        return parts, goal.get("at least", len(parts)), counters


def write(scenario: Scenario, reader: Reader, original: Original, mission: str, text: str) -> None:
    """Add the objectives of a mission. A mission that the table does not know has its goals as one objective."""
    lines = goal_lines(text)
    writer = _Writer(scenario, reader, original, mission)
    if not lines:
        return
    if (known := _entry(mission, lines)) is None:
        whole = "\n".join(lines)
        _ = writer.line(whole, whole).new_condition.timer(
            timer=FOREVER
        )  # Without a condition it would be done at once.
        return
    if "header" in known:
        line = lines[known["header"]]
        says, shown = _words(line), short(line)
        if counter := known.get("counter"):
            counted = writer.counter(counter["label"], [writer.conditions[n] for n in counter["conditions"]], [])
            shown = counter["says"].format(counted)
            says = f"{shown}\n{says}"
        _ = writer.line(says, shown, header=True).new_condition.timer(timer=FOREVER)
    for goal in known["goals"]:
        line = lines[goal["line"]]
        if "each gone" in goal:
            writer.each_gone(goal, line)
            continue
        keep = goal.get("keep", False)
        parts, needed, counters = ([], 0, []) if keep else writer.goal(goal)
        mark = goal.get("mark", NOT_NEEDED if keep else NEEDED)
        says, shown = _words(line), goal.get("screen", short(line))
        if counters:  # The number first, and the sentence of the original below it in the full list.
            shown = goal.get("says", "").format(*counters)
            says = f"{shown}\n{says}"
        says = "\n".join([says, *([more] if (more := goal.get("full")) else [])])
        made = writer.line(f"{mark}{says}", f"{mark}{shown}")
        if keep:
            _ = made.new_condition.timer(timer=FOREVER)
        else:
            writer.tick(made, parts, needed)
