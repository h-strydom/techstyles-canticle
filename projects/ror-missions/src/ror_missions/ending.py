"""Writes the triggers that end a mission: how you win, how an opponent wins, and who goes to war when.

Every way to win is a trigger that sees all goals of the way at once and names the winner. When a goal can be met in
more than one form, such as a Barracks of another age, the way gets one trigger for each form. So no trigger needs an
"or", and none depends on the order in which the game looks at them. You lose without a trigger when nothing is left.
"""

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from itertools import product

from ror_missions.allowed import WONDER, wonder_builders
from ror_missions.changes import ALLY, Ends, ends, guards, guards_things, reminded, still, wakes
from ror_missions.comfort import Comfort
from ror_missions.conversion import new_object, switched
from ror_missions.cursor import UnreadableError
from ror_missions.goals import (
    ENEMY,
    asks_for_conquest,
    asks_for_everything,
    enemies,
    goal_text,
    label,
    says_the_same,
    you,
)
from ror_missions.handover import hand_over
from ror_missions.limits import later_forms
from ror_missions.names import object_name
from ror_missions.opponents import has_town
from ror_missions.originals import AGES, MODES, SWITCHED, Condition, Object, Original, Player
from ror_missions.progress import show_race
from ror_missions.reinforcements import reinforce
from ror_missions.scouting import SEEN_FROM
from ror_missions.settings import all_settings
from ror_missions.signals import heard_lost, tell
from ror_missions.sources import last_longer
from ror_missions.tribute import ask
from ror_missions.waves import followed
from scenarios.library import Scenario, Trigger, new_trigger

VILLAGER, VILLAGER_GROUP = 83, 4  # A villager has another id for each kind of work, so his class is counted.
FINISHED = 2  # A building that still goes up has a lower state.
POPULATION, AGE, DISCOVERIES = 11, 6, 13  # What the original counts for each player. Below 4 are the resources.
RESOURCES = range(4)  # Food, wood, stone and gold have the same numbers in both games.
HELD_SECONDS = 1000  # 2000 years: https://ageofempires.fandom.com/wiki/Wonder_(Age_of_Empires)
SOON_SECONDS = 800  # So late comes the second notice: 400 years are left.
COUNTED_IN = 10  # Seconds. A trigger that starts again and again loses a little each time, so it starts seldom.
LARGER_OR_EQUAL, SET, ADD = 4, 1, 2
EQUAL = 0
_CHANGE_VARIABLE = 56  # The effect in a trigger.
DEFENSIVE, STAND_GROUND = 1, 2
SETTLED = 2  # Seconds. So late the stances of the start are set for sure.

type Step = Callable[[Trigger], object]


@dataclass(frozen=True)
class Line:
    """Things that get better by a technology. They may keep the id that they were made with (F-0010).

    So a goal counts their whole class once the technology is known. Whatever else has the class must not be there.
    The numbers are those of the game's data.
    """

    group: int
    technology: int
    others: tuple[int, ...] = ()


BETTER_BY_TECHNOLOGY = {
    "Sentry Tower": Line(52, 12),
    "Legion": Line(6, 77, (281, 531, 93, 358, 359)),  # Clubman, Axeman, Hoplite, Phalanx, Centurion.
}


@dataclass(frozen=True)
class Goal:
    """One thing that must be true. Any one of the steps is enough.

    Goals that count the same `forms` look at the same one, because all buildings of a player change together.
    """

    says: str
    steps: tuple[Step, ...]
    forms: tuple[int, ...] = ()


@dataclass(frozen=True)
class Way:
    """A player wins when all goals are met."""

    winner: Player
    goals: tuple[Goal, ...]


def _first_of(kind: int) -> tuple[int, ...]:
    """Give every id that a thing of the original can have in Return of Rome, with its later forms."""
    rome = new_object(kind)
    name = object_name(kind)
    built = switched((name,), "buildings") if name in SWITCHED else ()
    return tuple(sorted({rome, *built, *later_forms(rome)}))


class Reader:
    """Turns the goals of an original into what a trigger of Return of Rome can see."""

    def __init__(self, scenario: Scenario, original: Original, numbers: dict[int, int]) -> None:
        self._scenario: Scenario = scenario
        self._original: Original = original
        self._numbers: dict[int, int] = numbers
        self._variables: int = 0
        self._goals: dict[tuple[int, Condition], Goal] = {}
        self.found: dict[int, int] = {}  # For the number of the Discoveries: the variable that counts the person's.

    def _number(self, thing: int) -> int:
        if thing not in self._numbers:
            raise UnreadableError(f"A goal needs object {thing}, which is not on the new map.")
        return self._numbers[thing]

    def variable(self) -> int:
        """Give the number of a variable that nothing uses yet."""
        number = max(self._variables, _unused(self._scenario))
        self._variables = number + 1
        return number

    def beaten(self, number: int) -> Step:
        return lambda trigger: trigger.new_condition.player_defeated(source_player=number)

    def all_beaten(self, numbers: list[int]) -> Step:
        def step(trigger: Trigger) -> None:
            for number in numbers:
                _ = self.beaten(number)(trigger)

        return step

    def no_wonder(self, numbers: list[int], begun: list[int]) -> Step:
        """See that none of these players has a Wonder, finished or not.

        A trigger counts the finished ones only. `begun` are the variables that are 1 while one is being built.
        """
        (form,) = switched((WONDER,), "buildings")

        def step(trigger: Trigger) -> None:
            for number in numbers:
                _ = trigger.new_condition.own_fewer_objects(quantity=0, object_list=form, source_player=number)
            for variable in begun:
                _ = trigger.new_condition.variable_value(quantity=0, variable=variable, comparison=EQUAL)

        return step

    def holds(self, thing: int) -> Step:
        number, person = self._number(thing), you(self._original).number
        return lambda trigger: trigger.new_condition.capture_object(unit_object=number, source_player=person)

    def owns(self, name: str) -> tuple[Step, ...]:
        """See that the person has a finished building of this name, in any of its forms."""
        person = you(self._original).number
        whole = _area((0, 0, self._original.width - 1, self._original.height - 1))

        def seen(form: int) -> Step:
            return lambda trigger: trigger.new_condition.objects_in_area(
                quantity=1, object_list=form, source_player=person, object_state=FINISHED, **whole
            )

        return tuple(seen(form) for form in switched((name,), "buildings"))

    def reached(self, age: str) -> Step:
        (technology,) = switched((age,), "technologies")
        person = you(self._original).number
        return lambda trigger: trigger.new_condition.research_technology(source_player=person, technology=technology)

    def stock(self, name: str, amount: int) -> Condition:
        """Give the goal to have so much of a stock, as the originals write it."""
        number = ("Food", "Wood", "Stone", "Gold").index(name)
        return Condition("have", -1, you(self._original).number, (0, 0, 0, 0), number, amount, -1, -1)

    def goal(self, player: Player, condition: Condition) -> Goal:
        if (known := self._goals.get((player.number, condition))) is None:
            known = self._goals[player.number, condition] = self._goal(player, condition)
        return known

    def _goal(self, player: Player, condition: Condition) -> Goal:
        says = goal_text(self._original, condition)
        if condition.kind in ("create", "create in an area"):
            whole = (0, 0, self._original.width - 1, self._original.height - 1)
            area = condition.area if condition.kind == "create in an area" else whole
            return self._owned(says, player.number, condition, area)
        makers: dict[str, Callable[[Player, Condition], Goal]] = {
            "have": self._stock,
            "destroy several": self._several,
        }
        if condition.kind in makers:
            return makers[condition.kind](player, condition)
        return Goal(says, (self._simple(player.number, condition),))

    def lost(self, says: str, thing: Object) -> Goal:
        number = self._number(thing.id)
        return Goal(says, (lambda trigger: trigger.new_condition.destroy_object(unit_object=number),))

    def _simple(self, player: int, condition: Condition) -> Step:
        def step(trigger: Trigger) -> None:
            look = trigger.new_condition
            match condition.kind:
                case "capture":
                    _ = look.capture_object(unit_object=self._number(condition.target), source_player=player)
                case "destroy":
                    _ = look.destroy_object(unit_object=self._number(condition.target))
                case "bring to an area":
                    _ = look.bring_object_to_area(unit_object=self._number(condition.moved), **_area(condition.area))
                case "bring to an object":
                    _ = look.bring_object_to_object(
                        unit_object=self._number(condition.moved), next_object=self._number(condition.target)
                    )
                case "destroy all":
                    _none_left(trigger, condition.player, condition.object_kind)
                case "defeat a player":
                    _ = look.player_defeated(source_player=condition.player)
                case _:
                    raise UnreadableError(f"We do not know how to see the goal `{condition.kind}`.")

        return step

    def _owned(self, says: str, player: int, condition: Condition, area: tuple[int, ...]) -> Goal:
        forms = _first_of(condition.object_kind)

        def seen(form: int) -> Step:
            return lambda trigger: trigger.new_condition.objects_in_area(
                quantity=condition.number,
                object_list=form,
                source_player=player,
                object_state=FINISHED,
                **_area(area),
            )

        line = BETTER_BY_TECHNOLOGY.get(object_name(condition.object_kind))
        if line and line.others:  # Whoever converts enough of them needs no technology.
            return Goal(says, (_seen_of(line, player, condition.number, area), seen(forms[0])))
        if line:
            return Goal(says, (_seen_of(line, player, condition.number, area),))
        return Goal(says, tuple(seen(form) for form in forms), forms)

    def _stock(self, player: Player, condition: Condition) -> Goal:
        says = goal_text(self._original, condition)
        if condition.number == AGE:
            (technology,) = switched((AGES[condition.amount - 1],), "technologies")
            return Goal(
                says,
                (
                    lambda trigger: trigger.new_condition.research_technology(
                        source_player=player.number, technology=technology
                    ),
                ),
            )
        if condition.number == DISCOVERIES:
            return Goal(says, (self._found(player, condition.amount),))
        if condition.number not in (*RESOURCES, POPULATION):
            raise UnreadableError(f"We do not know how to count stock {condition.number}.")
        return Goal(
            says,
            (
                lambda trigger: trigger.new_condition.accumulate_attribute(
                    quantity=condition.amount, attribute=condition.number, source_player=player.number
                ),
            ),
        )

    def _found(self, player: Player, amount: int) -> Step:
        """Count the Discoveries that a player has found. In the original both players can have the same one."""
        variable = self.variable()
        person = player is you(self._original)
        if person:
            self.found[DISCOVERIES] = variable
        for thing in self._original.neutral:
            if object_name(thing.kind) == "Discovery":
                x, y, last = int(thing.x), int(thing.y), self._original.width - 1
                near = [min(last, max(0, each + step)) for step in (-SEEN_FROM, SEEN_FROM) for each in (x, y)]
                visit = new_trigger(self._scenario, f"{label(player)} finds the Discovery at ({x}, {y})")
                _ = visit.new_condition.objects_in_area(quantity=1, source_player=player.number, **_area(tuple(near)))
                _ = visit.new_effect.change_variable(quantity=1, operation=ADD, variable=variable)
                if person:  # He hears it at once. The ruins are his then, and take his colour.
                    message = f"Discovery found: <Discoveries> of {amount}."
                    _ = visit.new_effect.display_instructions(
                        source_player=player.number, display_time=10, message=message
                    )
        return lambda trigger: trigger.new_condition.variable_value(
            quantity=amount, variable=variable, comparison=LARGER_OR_EQUAL
        )

    def _several(self, _player: Player, condition: Condition) -> Goal:
        """See that several things of one kind are gone: those of the start, or one that somebody has to build first."""
        says = goal_text(self._original, condition)
        owner = condition.player
        if not condition.number:
            return Goal(says, (lambda trigger: trigger.new_condition.player_defeated(source_player=owner),))
        objects = next((each.objects for each in self._original.players if each.number == owner), ())
        there = [each for each in objects if each.kind == condition.object_kind]
        if len(there) == condition.number:

            def all_gone(trigger: Trigger) -> None:
                for thing in there:
                    _ = trigger.new_condition.destroy_object(unit_object=self._number(thing.id))

            return Goal(says, (all_gone,))
        if there or condition.number != 1:
            raise UnreadableError(f"We cannot count how many are lost for: {says}.")
        if object_name(condition.object_kind) != WONDER:
            raise UnreadableError(f"We cannot count how many are lost for: {says}.")
        # His script tells when it is lost, a half built one too. A defeated player's script is silent, so his
        # defeat counts, and a finished one that is gone.
        return Goal(says, (heard_lost(owner), self.beaten(owner), self._stood_and_gone(owner, condition.object_kind)))

    def _stood_and_gone(self, owner: int, kind: int) -> Step:
        (form,) = _first_of(kind)
        stood = self.variable()
        finished = new_trigger(self._scenario, f"{label(self._original.players[owner - 1])} has finished a Wonder")
        _ = finished.new_condition.own_objects(quantity=1, object_list=form, source_player=owner)
        _ = finished.new_effect.change_variable(quantity=1, operation=SET, variable=stood)

        def step(trigger: Trigger) -> None:
            _ = trigger.new_condition.variable_value(quantity=1, variable=stood, comparison=EQUAL)
            _none_left(trigger, owner, kind)

        return step


def _seen_of(line: Line, player: int, amount: int, area: tuple[int, ...]) -> Step:
    def step(trigger: Trigger) -> None:
        look, where = trigger.new_condition, _area(area)
        _ = look.research_technology(source_player=player, technology=line.technology)
        _ = look.objects_in_area(
            quantity=amount, object_group=line.group, source_player=player, object_state=FINISHED, **where
        )
        for other in line.others:
            _ = look.objects_in_area(quantity=1, object_list=other, source_player=player, inverted=1, **where)

    return step


def _area(area: tuple[int, ...]) -> dict[str, int]:
    x1, y1, x2, y2 = area
    return {"area_x1": min(x1, x2), "area_y1": min(y1, y2), "area_x2": max(x1, x2), "area_y2": max(y1, y2)}


def _none_left(trigger: Trigger, owner: int, kind: int) -> None:
    if new_object(kind) == VILLAGER:
        _ = trigger.new_condition.own_fewer_objects(quantity=0, object_group=VILLAGER_GROUP, source_player=owner)
        return
    for form in _first_of(kind):
        _ = trigger.new_condition.own_fewer_objects(quantity=0, object_list=form, source_player=owner)


def _defeats(players: Iterable[Player]) -> tuple[Goal, ...]:
    def fallen(number: int) -> Step:
        return lambda trigger: trigger.new_condition.player_defeated(source_player=number)

    return tuple(Goal(f"{label(player)} is defeated", (fallen(player.number),)) for player in players)


def _known_better(original: Original, reader: Reader, otherwise: Ends) -> Iterator[Way]:
    """Give the ways that somebody saw in the original, and that its file does not tell."""
    if "lost with" in otherwise:
        name = otherwise["lost with"]
        (dear,) = (thing for thing in you(original).objects if object_name(thing.kind) == name)
        yield Way(original.players[1], (reader.lost(f"{name} is dead", dear),))


def _ways(original: Original, reader: Reader, also: list[int], otherwise: Ends) -> Iterator[Way]:
    """Give every way to win. `also` names the players whose defeat wins as an item of comfort."""
    yield from _known_better(original, reader, otherwise)
    person = you(original)
    victory = original.victory
    named = {condition.number for condition in person.conditions if condition.kind == "have"}
    if victory["mode"] == MODES.index("custom") and (
        (victory["discoveries"] > 0 and DISCOVERIES not in named)
        or any(victory[name] > 0 for name in ("ruins", "artifacts", "exploration", "gold"))
    ):
        raise UnreadableError("The file asks everybody for something that we do not build yet.")
    for player in original.players:
        if player.conditions:
            yield Way(player, tuple(reader.goal(player, each) for each in dict.fromkeys(player.conditions)))
    # When the file asks for all goals together, the objectives still name only the player's own.
    strict = asks_for_everything(original) and bool(person.conditions)
    wanted = asks_for_conquest(original) and "no conquest" not in otherwise
    if wanted and enemies(original) and not says_the_same(original) and not strict:
        yield Way(person, _defeats(enemies(original)))
    if also:
        yield Way(person, _defeats(player for player in original.players if player.number in also))


def _choices(goals: tuple[Goal, ...]) -> Iterator[list[Step]]:
    """Give every set of steps that meets all goals."""
    keys = list(dict.fromkeys(goal.forms or (-number,) for number, goal in enumerate(goals, start=1)))
    most = dict.fromkeys(keys, 1)
    for number, goal in enumerate(goals, start=1):
        most[goal.forms or (-number,)] = len(goal.steps)
    for picked in product(*(range(most[key]) for key in keys)):
        chosen = dict(zip(keys, picked, strict=True))
        yield [goal.steps[chosen[goal.forms or (-number,)]] for number, goal in enumerate(goals, start=1)]


def _write(scenario: Scenario, way: Way) -> None:
    says = f"{label(way.winner)} wins: {'; '.join(goal.says for goal in way.goals)}"
    for steps in _choices(way.goals):
        end = new_trigger(scenario, says)
        for step in steps:
            _ = step(end)
        _ = end.new_effect.declare_victory(source_player=way.winner.number, enabled=1)


def _unused(scenario: Scenario) -> int:
    """Return the number of a variable that no trigger changes yet."""
    used = [
        effect.variable
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.effect_type == _CHANGE_VARIABLE
    ]
    return max(used, default=-1) + 1


def _hold(scenario: Scenario, person: int, player: Player, what: str, steps: tuple[list[Step], list[Step]]) -> int:
    """Let a player win who holds something long enough. When he loses it, the time begins again.

    A trigger that waits goes on from where it was when it is switched off and on again. So a variable counts the time,
    and whoever loses the thing begins at 0.
    """
    held, lost = steps
    time = _unused(scenario)
    begins = new_trigger(scenario, f"{label(player)} holds {what}")
    counts = new_trigger(scenario, f"{label(player)} still holds {what}")
    wins = new_trigger(scenario, f"{label(player)} wins: holds {what} for 2000 years")
    breaks = [new_trigger(scenario, f"{label(player)} loses {what}") for _ in lost]
    for step in held:
        _ = step(begins)
    _ = begins.new_effect.activate_trigger(trigger_id=counts.trigger_id)
    _ = begins.new_effect.display_instructions(
        source_player=person,
        display_time=20,
        message=f"{player.name}: {what}. In 2000 years this wins.",
    )
    counts.enabled, counts.looping = False, True
    _ = counts.new_condition.timer(timer=COUNTED_IN)
    _ = counts.new_effect.change_variable(quantity=COUNTED_IN, operation=ADD, variable=time)
    _ = wins.new_condition.variable_value(quantity=HELD_SECONDS, variable=time, comparison=LARGER_OR_EQUAL)
    _ = wins.new_effect.declare_victory(source_player=player.number, enabled=1)
    for one, step in zip(breaks, lost, strict=True):
        one.enabled = False
        _ = step(one)
        _ = begins.new_effect.activate_trigger(trigger_id=one.trigger_id)
        _ = one.new_effect.deactivate_trigger(trigger_id=counts.trigger_id)
        _ = one.new_effect.change_variable(quantity=0, operation=SET, variable=time)
        for other in breaks:
            if other is not one:
                _ = one.new_effect.deactivate_trigger(trigger_id=other.trigger_id)
        _ = one.new_effect.activate_trigger(trigger_id=begins.trigger_id)
    return time


def _remind(scenario: Scenario, person: int, player: Player, time: int) -> None:
    soon = new_trigger(scenario, f"{label(player)} wins soon")
    _ = soon.new_condition.variable_value(quantity=SOON_SECONDS, variable=time, comparison=LARGER_OR_EQUAL)
    message = f"{player.name}: in 400 years their Wonder wins."
    _ = soon.new_effect.display_instructions(source_player=person, display_time=20, message=message)


def _hold_wonder(scenario: Scenario, original: Original, player: Player) -> int:
    (wonder,) = switched((WONDER,), "buildings")
    whole = _area((0, 0, original.width - 1, original.height - 1))

    def finished(*, inverted: bool) -> Step:
        return lambda trigger: trigger.new_condition.objects_in_area(
            quantity=1,
            object_list=wonder,
            source_player=player.number,
            object_state=FINISHED,
            inverted=int(inverted),
            **whole,
        )

    steps = ([finished(inverted=False)], [finished(inverted=True)])
    return _hold(scenario, you(original).number, player, "a Wonder", steps)


def _standard(scenario: Scenario, original: Original, numbers: dict[int, int], soon: list[int]) -> None:
    """Write the standard rules: a Wonder that stands, or all Ruins or all Artifacts, for 2000 years."""

    def his(thing: Object, owner: int, *, inverted: bool) -> Step:
        return lambda trigger: trigger.new_condition.capture_object(
            unit_object=numbers[thing.id], source_player=owner, inverted=int(inverted)
        )

    for player in wonder_builders(original):
        time = _hold_wonder(scenario, original, player)
        if player.number in soon:
            _remind(scenario, you(original).number, player, time)
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    for name, what in (("Ruins", "all Ruins"), ("Artifact", "all Artifacts")):
        found = [thing for thing in things if object_name(thing.kind) == name]
        for player in original.players if found else ():
            _ = _hold(
                scenario,
                you(original).number,
                player,
                what,
                (
                    [his(thing, player.number, inverted=False) for thing in found],
                    [his(thing, player.number, inverted=True) for thing in found],
                ),
            )


def _war(trigger: Trigger, person: int, number: int) -> None:
    for one, other in ((number, person), (person, number)):
        _ = trigger.new_effect.change_diplomacy(diplomacy=ENEMY, source_player=one, target_player=other)


def war_when_left(scenario: Scenario, person: int, number: int, who: str) -> Trigger:
    """Begin a war as soon as the person has a player no longer as an ally: Neutral or Enemy, either one."""
    left = new_trigger(scenario, f"you are no ally of {who} any more")
    _ = left.new_condition.timer(timer=SETTLED)
    _ = left.new_condition.diplomacy_state(quantity=ALLY, inverted=1, source_player=person, target_player=number)
    _war(left, person, number)
    return left


def _wake(scenario: Scenario, original: Original, numbers: dict[int, int], mission: str) -> None:
    """Let a player who waits go to war when the person ends the alliance, or when he begins it himself."""
    person = you(original).number
    for number in wakes(mission):
        him = next(player for player in original.players if player.number == number)
        _ = war_when_left(scenario, person, number, label(him))
        for thing in original.neutral if number in guards_things(mission) else ():
            if object_name(thing.kind) == "Artifact":
                taken = new_trigger(scenario, f"you take what {label(him)} guards")
                _ = taken.new_condition.capture_object(unit_object=numbers[thing.id], source_player=person)
                _war(taken, person, number)
        if all_settings().get(mission, {}).get(str(number), {}).get("attack", {}).get("turns"):
            begins = new_trigger(scenario, f"{label(him)} goes to war with you")
            _ = begins.new_condition.ai_signal(ai_signal=number)  # His script sends it.
            _war(begins, person, number)


def _call(scenario: Scenario, original: Original, numbers: dict[int, int], mission: str) -> None:
    """Tell the script of an opponent that the person took what he guards. His number is the number of the event."""
    for player in original.players:
        for thing in followed(original, player, mission):
            taken = new_trigger(scenario, f"{label(player)} hears that you have the {object_name(thing.kind)}")
            _ = taken.new_condition.capture_object(unit_object=numbers[thing.id], source_player=you(original).number)
            _ = taken.new_effect.ai_script_goal(ai_script_goal=player.number)


def _stand(scenario: Scenario, original: Original, numbers: dict[int, int], mission: str) -> None:
    """Give the soldiers of a player who is to stay at his places their stance.

    One who stands still hits only whoever comes within reach. A guard also goes a little way, and comes back.
    """
    for players, stance, says in (
        (still(mission), STAND_GROUND, "stands still"),
        (guards(mission), DEFENSIVE, "stands guard"),
    ):
        for player in original.players:
            if player.number in players:
                order = new_trigger(scenario, f"{label(player)} {says}")
                _ = order.new_condition.timer(timer=1)
                _ = order.new_effect.change_object_stance(
                    source_player=player.number,
                    selected_object_ids=[numbers[thing.id] for thing in player.objects],
                    attack_stance=stance,
                )


def end(scenario: Scenario, original: Original, numbers: dict[int, int], mission: str, comfort: Comfort) -> Reader:
    """Write how a mission ends. `original` is the bare original, because its stances say who counts as an enemy.

    The reader that is returned knows how each goal is seen. The objectives use it.

    Raises:
        UnreadableError: a goal cannot be seen by a trigger, or we do not know how.
    """
    otherwise, also = ends(mission), comfort.conquest.get(mission, [])
    reader = Reader(scenario, original, numbers)
    for way in list(_ways(original, reader, also, otherwise)):
        _write(scenario, way)
    for player in original.players:
        if player.number in otherwise.get("a Wonder wins for", []):
            _ = _hold_wonder(scenario, original, player)
    if original.victory["mode"] == MODES.index("standard"):
        _standard(scenario, original, numbers, reminded(mission))
    hand_over(scenario, original, numbers)
    reinforce(scenario, original, numbers, mission)
    _wake(scenario, original, numbers, mission)
    show_race(scenario, original, reader.variable)
    ask(scenario, original, mission)
    _call(scenario, original, numbers, mission)
    tell(scenario, original, mission)
    _stand(scenario, original, numbers, mission)
    for player in original.players:
        if has_town(player, mission):
            last_longer(scenario, player.number, label(player))
    return reader
