"""The searches of a script, its groups and its marks.

A search keeps what it holds from rule to rule until a reset, and finds our own the oldest first (an assumption, after
comments in waves.py and mixing.py).
"""

import math
from collections.abc import Callable

from script_model.facts import comparison
from script_model.men import Man, Spot
from script_model.script import Words
from script_model.state import GROUP_HOLDS, State

type Act = Callable[[], None]

# The numbers of what can be read of a man (our_scripts.NUMBERS).
ID, INDEX, TYPE, CLASS_OF, ACTION, DISTANCE, FLAG = 0, -1, 1, 2, 5, 44, 73
PLAYER, PERSON = 20, 1
BUSY, IDLE = 600, -1
GUARDED_GROUPS = ("wave", "raid", "raid-two", "landing", "fleet")


def _away(state: State, at: Spot) -> float:
    return math.dist(at, state.point)


def _read(state: State, what: int, thing: Man | Spot, index: int) -> int:
    """Give a value of a man, or of the person's camp, which is only a place."""
    if not isinstance(thing, Man):
        camp = {INDEX: index, FLAG: state.assumed.ungrouped, DISTANCE: int(_away(state, thing)), ACTION: IDLE}
        return camp.get(what, 903 if what == CLASS_OF else 0)
    if what == FLAG:
        return state.assumed.ungrouped if thing.flag == -2 else thing.flag
    values = {
        PLAYER: PERSON if thing.converted else state.own,
        ID: thing.number,
        INDEX: index,
        TYPE: thing.unit,
        CLASS_OF: thing.kind,
        ACTION: BUSY if thing.to else IDLE,
    }
    return int(_away(state, thing.at)) if what == DISTANCE else values.get(what, 0)


def reset(state: State) -> None:
    state.ours, state.theirs, state.between = [], [], (-1, -1)


def compile_search(state: State, words: Words, seen: frozenset[int]) -> Act | None:
    match words:
        case ["up-full-reset-search"]:
            return lambda: reset(state)
        case ["up-reset-search", one, two, three, four]:
            return lambda: _reset_part(state, "1" in (one, two), "1" in (three, four))
        case _:
            return _narrow(state, words, seen)


def _narrow(state: State, words: Words, seen: frozenset[int]) -> Act | None:  # noqa: PLR0911 one case each
    """Give what a search looks for, and what it drops."""
    match words:
        case ["up-filter-distance", _, low, _, high]:
            between = state.value(low), state.value(high)
            return lambda: setattr(state, "between", between)
        case ["up-set-target-point", name]:
            goal = state.value(name)
            return lambda: setattr(state, "point", state.place(goal))
        case ["up-find-local", _, kind, how, most]:
            return _find(state, state.value(kind), how, state.value(most))
        case ["up-find-remote", _, kind, *_]:
            return _find_remote(state, state.value(kind), seen)
        case ["up-remove-objects", side, what, how, value]:
            return _remove(state, state.value(side), state.value(what), how, value)
        case ["up-clean-search", side, what, order]:
            return _sort(state, state.value(side), state.value(what), order != "1")
        case ["up-get-search-state", name]:
            return _search_state(state, state.value(name))
        case ["up-get-object-data", what, name]:
            return _object_data(state, state.value(what), state.value(name))
        case _:
            return None


def _object_data(state: State, what: int, goal: int) -> Act:
    """Read a value of the object that is targeted. Without one the goal stays as it is (an assumption)."""

    def act() -> None:
        if state.target is not None:
            state.goals[goal] = _read(state, what, state.target, 0)

    return act


def _reset_part(state: State, ours: bool, theirs: bool) -> None:
    state.ours = [] if ours else state.ours
    state.theirs = [] if theirs else state.theirs


def _find(state: State, kind: int, how: str, most: int) -> Act:
    by_goal = how.startswith("g:")

    def act() -> None:
        wanted = state.goal(most) if by_goal else most
        found, (low, high), point = 0, state.between, state.point
        have = {man.number for man in state.ours}
        for man in state.of_kind(kind):  # The oldest first.
            if found >= wanted:
                return
            if man.aboard or man.number in have:
                continue
            if low >= 0 or high >= 0:
                far = math.dist((man.x, man.y), point)
                if far < low or (high >= 0 and far > high):
                    continue
            state.ours.append(man)
            found += 1

    return act


def _find_remote(state: State, kind: int, seen: frozenset[int]) -> Act:
    def act() -> None:
        high = state.between[1]
        if (
            kind in seen
            and state.camp
            and state.sight[0] <= state.time <= state.sight[1]
            and (high < 0 or _away(state, state.camp) <= high)
        ):
            state.theirs.append(state.camp)

    return act


def _remove(state: State, side: int, what: int, how: str, value: str) -> Act:
    holds = comparison(state, how, value)

    def act() -> None:
        if side == 1:
            state.ours = [man for place, man in enumerate(state.ours) if not holds(_read(state, what, man, place))]
        else:
            state.theirs = [at for place, at in enumerate(state.theirs) if not holds(_read(state, what, at, place))]

    return act


def _sort(state: State, side: int, what: int, falling: bool) -> Act:
    def act() -> None:
        if what != DISTANCE:
            return
        if side == 1:
            state.ours.sort(key=lambda man: _away(state, man.at), reverse=falling)
        else:
            state.theirs.sort(key=lambda at: _away(state, at), reverse=falling)

    return act


def _search_state(state: State, first: int) -> Act:
    def act() -> None:
        # Four numbers. The third is that of the others, which is how our scripts use it (an assumption).
        for place, number in enumerate((len(state.ours), 0, len(state.theirs), 0)):
            state.goals[first + place] = number

    return act


def compile_group(state: State, words: Words) -> Act | None:
    match words:
        case ["up-create-group", _, _, _, group]:
            return _create(state, state.value(group))
        case ["up-reset-group", _, group]:
            number = state.value(group)
            return lambda: _empty(state, number)
        case ["up-modify-group-flag", on, _, group]:
            return _mark(state, on == "1", state.value(group))
        case ["up-set-group", _, _, group]:
            number = state.value(group)
            return lambda: setattr(state, "ours", list(state.members(number)))
        case _:
            return None


def _create(state: State, group: int) -> Act:
    def act() -> None:
        # Making a group anew leaves the old one counted until the next pass (a guess, unless it counts at once).
        state.groups[group] = state.ours[:GROUP_HOLDS]
        if state.assumed.at_once:
            state.counted[group] = state.groups[group]
        if state.ours or group in (state.names.get("raid"), state.names.get("raid-two")):
            state.log.append((state.time, group, list(state.groups[group])))

    return act


def _empty(state: State, group: int) -> None:
    """Empty a group at once, also in what is counted (a guess)."""
    state.groups[group] = []
    state.counted[group] = []


def _mark(state: State, on: bool, group: int) -> Act:
    def act() -> None:
        for man in state.members(group):
            man.flag = group if on else -2

    return act
