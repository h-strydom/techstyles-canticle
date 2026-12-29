"""Runs the rules of one script in order, pass after pass."""

import math
from typing import TYPE_CHECKING, NamedTuple

from script_model.actions import compile_action
from script_model.facts import Ask, compile_fact
from script_model.kinds import FIGHTERS, SHIPS, SOLDIERS, TRANSPORT
from script_model.men import Man, walk
from script_model.opponents import units as training
from script_model.script import Rule, read
from script_model.searches import Act
from script_model.state import PASS, Assumptions, State

if TYPE_CHECKING:
    from script_model.opponents import Opponent

# What the person's camp shows: a building, a villager, a ship, a Dock, his soldiers.
SEEN = frozenset({903, 904, SHIPS, TRANSPORT, 45}) | SOLDIERS
NEAR_CAMP = 8  # Tiles. A fighter so near to it dies after `DIES_AFTER` seconds on average (left out: fights).
DIES_AFTER = 90


class _Ready(NamedTuple):
    place: int  # Its number in the script.
    facts: list[Ask]
    actions: list[Act]
    once: bool


def _compile(state: State, rule: Rule, trained: dict[int, str], units: dict[int, tuple[str, int]]) -> _Ready | None:
    """Leave out a rule that can never run, or that does nothing in the model."""
    facts = [compile_fact(state, fact, trained) for fact in rule.facts]
    actions = [compile_action(state, words, SEEN, units) for words in rule.actions if words != ("disable-self",)]
    kept = [action for action in actions if action is not None]
    aims = any(fact[0] == "up-set-target-object" for fact in rule.facts)  # Asking for a man chooses him.
    if False in facts or not (kept or aims):
        return None
    asks = [fact for fact in facts if not isinstance(fact, bool)]
    return _Ready(rule.number, asks, kept, ("disable-self",) in rule.actions)


class Model:
    def __init__(self, opponent: "Opponent", level: int, assumed: Assumptions) -> None:
        names, rules = read(opponent.text)
        self.state: State = State(names, level, assumed, opponent.home, opponent.number, yards=opponent.yards)
        for unit, name, kind, x, y in opponent.men:
            self.state.add(unit, name, kind, (x, y))
        units = training()
        trained = {unit: name for unit, (name, _) in units.items()}
        compiled = (_compile(self.state, rule, trained, units) for rule in rules)
        self._rules: list[_Ready] = [each for each in compiled if each is not None]
        self._off: list[bool] = [False] * len(self._rules)
        self.dies: bool = True

    def convert(self, man: Man) -> None:
        """Give him to the person, as a Priest does. No search of ours finds him now, but the groups still hold him."""
        man.converted, man.to, man.ship = True, None, None
        self.state.men = [each for each in self.state.men if each is not man]
        self.state.sorted_at = -1

    def run(self, until: int) -> None:
        """Run until this second of the game. It can go on from there."""
        state = self.state
        while state.time < until:
            state.time += PASS
            state.counted = {group: list(who) for group, who in state.groups.items()}
            state.rang = {timer for timer, due in state.timers.items() if state.time >= due}
            self._pass()
            if state.camp is None and "gl-camp-x" in state.names:
                state.camp = state.place(state.names["gl-camp-x"])
            self._move()

    def _pass(self) -> None:
        state, off = self.state, self._off
        for number, ready in enumerate(self._rules):
            if off[number]:
                continue
            for fact in ready.facts:
                if not fact():
                    break
            else:
                state.rule = ready.place
                for action in ready.actions:
                    action()
                off[number] = ready.once

    def _move(self) -> None:
        state = self.state
        for man in state.men:
            if not man.aboard:
                walk(man, PASS)
                if man.ship and man.to is None:  # He has reached his ship.
                    man.aboard = True
                    man.ship.cargo.append(man)
        if state.camp and self.dies:
            self._fall(state.camp)

    def _fall(self, camp: tuple[float, float]) -> None:
        state = self.state
        dead: set[Man] = set()
        for man in state.men:
            near = man.kind in FIGHTERS and not man.aboard and math.dist(man.at, camp) < NEAR_CAMP
            if near and state.dice.random() < PASS / DIES_AFTER:  # The dice is thrown only for who is near.
                dead.add(man)
        if not dead:
            return
        state.men = [man for man in state.men if man not in dead]
        state.sorted_at = -1
        for groups in (state.groups, state.counted):
            for group, who in groups.items():
                groups[group] = [man for man in who if man not in dead]
