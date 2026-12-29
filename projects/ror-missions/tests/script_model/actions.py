"""The other actions of a script: goals, points, orders, timers and training. What is not known does nothing."""

import math
from collections.abc import Callable

from script_model.facts import target
from script_model.kinds import TRANSPORT
from script_model.men import Man, Spot
from script_model.script import Words
from script_model.searches import Act, compile_group, compile_search
from script_model.state import Order, State

VILLAGERS = 20  # So many gather (left out: the economy).
MOVE, GARRISON, UNLOAD, GATHER, ATTACK_MOVE = 1, 7, 9, 11, 19
TRAINS_EVERY = 20
QUIET = (10 * 60, 20 * 60)  # The seconds in which the men at home are watched.
APART = 3  # Tiles. Two orders of one pass that name places farther apart cancel each other.


def compile_action(state: State, words: Words, seen: frozenset[int], units: dict[int, tuple[str, int]]) -> Act | None:
    """Give what the action does, or nothing when the model leaves it out."""
    found = compile_search(state, words, seen) or compile_group(state, words)
    found = found or _numbers(state, words, units) or _order(state, words) or _other(state, words, units)
    if found is not None:
        return found
    state.unknown.add(words[0])
    return None


def _changed(how: str, now: int, other: int) -> int:
    if how == "/":
        return round(now / other) if other else now  # The game rounds. What it does with a half is not known.
    if how == "mod":
        return now % other if other else now
    change: dict[str, Callable[[], int]] = {
        "=": lambda: other,
        "+": lambda: now + other,
        "-": lambda: now - other,
        "*": lambda: now * other,
        "min": lambda: min(now, other),
        "max": lambda: max(now, other),
    }
    return change[how]()


def _numbers(state: State, words: Words, units: dict[int, tuple[str, int]]) -> Act | None:
    match words:
        case ["set-goal", name, value]:
            goal, number = state.value(name), state.value(value)
            return lambda: state.goals.__setitem__(goal, number)
        case ["up-modify-goal", name, how, value]:
            goal, other, sign = state.value(name), state.value(value), how.partition(":")[2]
            by_goal = how.startswith("g:")
            return lambda: state.goals.__setitem__(
                goal, _changed(sign, state.goal(goal), state.goal(other) if by_goal else other)
            )
        case ["up-get-fact", what, kind, name]:
            goal = state.value(name)
            unit = units.get(state.value(kind), ("", 0))[0]
            return lambda: state.goals.__setitem__(goal, _fact_value(state, what, unit))
        case _:
            return _points(state, words)


def _points(state: State, words: Words) -> Act | None:
    match words:
        case ["up-get-point", what, name]:
            return _get_point(state, state.value(what), state.value(name))
        case ["up-get-point-distance", one, other, name]:
            first, second, goal = state.value(one), state.value(other), state.value(name)
            return lambda: state.goals.__setitem__(goal, int(math.dist(state.place(first), state.place(second))))
        case ["up-copy-point", to, name]:
            target, source = state.value(to), state.value(name)
            return lambda: state.set_place(target, state.place(source))
        case _:
            return None


def _fact_value(state: State, what: str, unit: str) -> int:
    if what == "game-time":
        return state.time
    if what == "unit-type-count-total":
        return state.count(unit) if unit else VILLAGERS
    return VILLAGERS


def _get_point(state: State, what: int, goal: int) -> Act:
    def act() -> None:
        at = state.target.at if isinstance(state.target, Man) else state.target
        state.set_place(goal, state.home if what == 9 or at is None else at)  # 9 is the place of its own.

    return act


def _is_away(state: State, man: Man) -> bool:
    return any(
        man in state.groups.get(state.names.get(group, -1), []) for group in ("wave", "raid", "raid-two", "landing")
    )


def _go(state: State, man: Man, to: Spot) -> None:
    """Give a man an order to walk, and note when two rules of one pass give him two that cancel each other."""
    last = state.orders.get(man.number)
    if last and last.pass_of == state.time and last.rule != state.rule and math.dist(last.to, to) > APART:
        state.crossed.append(f"{man.name} at {state.time} s: rules {last.rule} and {state.rule}")
    before = last.before if last else None
    if last and math.dist(last.to, to) > APART:
        if (
            before
            and math.dist(before, to) <= APART
            and QUIET[0] <= state.time < QUIET[1]
            and man.kind != TRANSPORT
            and not _is_away(state, man)
        ):
            state.tossed[f"{man.name} {man.number}"] += 1
        before = last.to
    state.orders[man.number] = Order(state.time, state.rule, to, before)
    man.to, man.ship = to, None


def _order(state: State, words: Words) -> Act | None:
    match words:
        case ["up-set-target-object", side, how, index]:
            ask = target(state, state.value(side), how, state.value(index))
            return lambda: _ignore(ask())
        case ["up-target-point", name, action, *_]:
            goal, what = state.value(name), state.value(action)
            return lambda: _to_point(state, state.place(goal), what)
        case ["up-target-objects", _, action, *_]:
            return lambda: _to_object(state, state.value(action))
        case _:
            return None


def _ignore(_found: bool) -> None:
    return


def _to_point(state: State, at: Spot, action: int) -> None:
    if action in (MOVE, ATTACK_MOVE):
        for man in state.ours:
            _go(state, man, at)
    elif action == GATHER:  # What he trains walks to this place from now on.
        state.gather.update({building.at: at for building in state.ours})
    elif action == UNLOAD:
        for ship in state.ours:
            _go(state, ship, at)
            if math.dist(ship.at, at) <= 2 * APART:
                _unload(ship)


def _unload(ship: Man) -> None:
    for man in ship.cargo:
        man.x, man.y, man.aboard, man.ship = ship.x, ship.y, False, None
    ship.cargo = []


def _to_object(state: State, action: int) -> None:
    if action == GARRISON and isinstance(state.target, Man):
        ship = state.target
        for man in state.ours:
            _go(state, man, ship.at)
            man.ship = ship
    elif state.theirs:
        for man in state.ours:
            _go(state, man, state.theirs[0])


def _other(state: State, words: Words, units: dict[int, tuple[str, int]]) -> Act | None:
    match words:
        case ["enable-timer", timer, seconds]:
            number, wait = state.value(timer), state.value(seconds)
            return lambda: state.timers.__setitem__(number, state.time + wait)
        case ["disable-timer", timer]:
            number = state.value(timer)
            return lambda: _stop(state, number)
        case ["train", kind]:
            unit = state.value(kind)
            return lambda: _train(state, unit, units)
        case ["acknowledge-event", "trigger", signal]:
            number = state.value(signal)
            return lambda: state.signals.discard(number)
        case _:
            return None


def _stop(state: State, timer: int) -> None:
    _ = state.timers.pop(timer, None)
    state.rang.discard(timer)


def _train(state: State, unit: int, units: dict[int, tuple[str, int]]) -> None:
    if unit in units:
        name, kind = units[unit]
        beside = state.home[0] + 5, state.home[1] + 5
        door = state.yards.get(kind, beside)
        state.add(unit, name, kind, door)
        state.men[-1].to = state.gather.get(door)
        state.trains_at[unit] = state.time + TRAINS_EVERY
