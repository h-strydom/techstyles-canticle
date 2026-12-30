"""Turns a fact of a rule into a question to the state. What the model does not know is never true."""

import operator
from collections.abc import Callable

from script_model.script import Fact, Words
from script_model.state import State

type Ask = Callable[[], bool]

OPS: dict[str, Callable[[int, int], bool]] = {
    "==": operator.eq,
    "!=": operator.ne,
    ">=": operator.ge,
    "<=": operator.le,
    ">": operator.gt,
    "<": operator.lt,
}
FIRST_CLASS = 900  # From this number on a script means a class of the game.
STOCK = 500  # What lies unused, of each kind: never rich, never poor (left out: prices and stocks).
TRAINS_EVERY = 20  # Seconds (left out: prices, buildings).


def compile_fact(state: State, fact: Fact, trained: dict[int, str]) -> Ask | bool:
    """Give the question, or the answer when it is the same in the whole run."""
    if len(fact) == 2 and isinstance(fact[1], list):
        return _joined(str(fact[0]), [compile_fact(state, each, trained) for each in fact[1]])
    words: Words = tuple(str(each) for each in fact)
    return _simple(state, words, trained)


def _joined(how: str, parts: list[Ask | bool]) -> Ask | bool:
    if how == "not":
        part = parts[0]
        return (not part) if isinstance(part, bool) else lambda: not part()
    decides = how == "or"  # So one part of this value settles it.
    if any(part is decides for part in parts):
        return decides
    asks = [part for part in parts if not isinstance(part, bool)]
    if not asks:
        return not decides
    join = any if decides else all
    return lambda: join(part() for part in asks)


def comparison(state: State, how: str, word: str) -> Callable[[int], bool]:
    """Compare a number with what stands after `how`: a constant, or with `g:` a goal."""
    ask, value = OPS[how.rpartition(":")[2]], state.value(word)
    if how.startswith("g:"):
        return lambda number: ask(number, state.goal(value))
    return lambda number: ask(number, value)


def _simple(state: State, words: Words, trained: dict[int, str]) -> Ask | bool:  # noqa: PLR0911 one case each
    match words:
        case ["true"]:
            return True
        case ["goal", name, value]:
            goal, wanted = state.value(name), state.value(value)
            goals = state.goals
            return lambda: goals.get(goal, -1) == wanted
        case ["up-compare-goal", name, how, value]:
            goals, goal = state.goals, state.value(name)
            ask, other = OPS[how.rpartition(":")[2]], state.value(value)
            if how.startswith("g:"):
                return lambda: ask(goals.get(goal, -1), goals.get(other, -1))
            return lambda: ask(goals.get(goal, -1), other)
        case ["timer-triggered", timer]:
            number = state.value(timer)
            return lambda: number in state.rang
        case ["difficulty", how, value]:
            return comparison(state, how, value)(state.level)
        case _:
            return _held(state, words, trained)


def _held(state: State, words: Words, trained: dict[int, str]) -> Ask | bool:
    """Ask about what the script holds: groups, searches and signals."""
    match words:
        case ["up-group-size", _, group, how, value]:
            number, holds = state.value(group), comparison(state, how, value)
            return lambda: holds(len(state.members(number)))
        case ["up-set-target-object", side, how, index]:
            return target(state, state.value(side), how, state.value(index))
        case ["event-detected", "trigger", signal]:
            number = state.value(signal)
            return lambda: number in state.signals
        case _:
            return _economy(state, words, trained)


def _economy(state: State, words: Words, trained: dict[int, str]) -> Ask | bool:
    match words:
        case ["can-train", kind]:
            unit = state.value(kind)
            return lambda: state.time >= state.trains_at.get(unit, 0)
        case ["unit-type-count-total", kind, how, value]:
            number, holds = state.value(kind), comparison(state, how, value)
            if number >= FIRST_CLASS:
                return lambda: holds(sum(man.kind == number for man in state.men))
            name = trained.get(number, "")
            return lambda: holds(state.count(name))
        case ["food-amount" | "wood-amount" | "gold-amount" | "stone-amount", how, value]:
            return comparison(state, how, value)(STOCK)
        case ["game-time", how, value]:
            holds = comparison(state, how, value)
            return lambda: holds(state.time)
        case _:
            state.unknown.add(words[0])
            return False


def target(state: State, side: int, how: str, index: int) -> Ask:
    def ask() -> bool:
        found = state.ours if side == 1 else state.theirs
        place = state.goal(index) if how.startswith("g:") else index
        if not 0 <= place < len(found):
            return False
        state.target = found[place]
        return True

    return ask
