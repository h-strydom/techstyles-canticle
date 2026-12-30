"""A man whom a Priest of the person converts gets no order of ours from then on (#4337)."""

import re
from concurrent.futures import ProcessPoolExecutor
from typing import cast

import pytest
from mission_reading import rules
from script_model.men import Man
from script_model.model import Model
from script_model.opponents import LEVELS, Opponent, names, opponent
from script_model.play import send
from script_model.state import PASS, Assumptions

from ror_missions.suite.entry import Entry
from ror_missions.suite.maps import built
from ror_missions.suite.turned import BY_HAND

PROCESSES = 4
END, EVERY, TOLD = 25 * 60, 60, 5 * 60
# What gives a stored man an order or a mark, or puts him into a group, or asks where he is.
ACTS = ("up-target-point", "up-target-objects", "up-modify-group-flag", "up-create-group", "up-set-target-object")


def _unguarded(name: str) -> str:
    """Name the script when a stored group reaches an order before who is no longer his is dropped from the search."""
    him = opponent(name)
    own = f"(up-remove-objects 1 20 != {him.number})"  # 1 is the local search, 20 the owner.
    for rule in rules(him.text):
        for part in rule.split("(up-set-group 1 ")[1:]:
            if own not in part or any(f"({act} " in part.split(own)[0] for act in ACTS):
                return f"{name}: {' '.join(rule.split())[:200]}"
    return ""


class _Watch:
    """Those who changed sides, and what has reached them since."""

    def __init__(self, him: Opponent) -> None:
        self.name: str = him.name
        self.model: Model = Model(him, LEVELS["hard"], Assumptions())
        named = cast("list[str]", re.findall(r"\(up-set-group 1 c: ([\w-]+)\)", him.text))
        self.loaded: set[int] = {self.model.state.value(group) for group in named}
        self.gone: list[tuple[Man, int]] = []  # Each with the second in which he changed sides.
        self.settled: dict[int, int] = {}  # His mark once no group holds him.
        self.faults: set[str] = set()

    def turn(self) -> None:
        """Convert the first of each group who is still his."""
        state = self.model.state
        for group in list(state.groups):
            if mine := [man for man in state.groups[group] if not man.converted]:
                self.model.convert(mine[0])
                self.gone.append((mine[0], state.time))

    def look(self, man: Man, second: int) -> None:
        state = self.model.state
        order = state.orders.get(man.number)
        if order and order.pass_of > second:
            self._fault(f"a {man.name} gets an order {order.pass_of - second} s after he changed sides")
        # In the pass in which he changes sides a group may still hold him, and a mark for all of it reaches him.
        if state.time == second + 2 * PASS:
            self.settled[man.number] = man.flag
        if state.time <= second + 2 * PASS:
            return
        if man.flag != self.settled[man.number]:
            self._fault(f"the mark of a {man.name} is changed after he changed sides")
        if any(man in state.groups.get(group, []) for group in self.loaded):
            self._fault(f"a group still holds a {man.name} who changed sides")

    def _fault(self, what: str) -> None:
        self.faults.add(f"{self.name}: {what}")


def _change_sides(him: Opponent) -> list[str]:
    """Convert one man of each group every minute, and see that nothing of ours reaches any of them again."""
    watch = _Watch(him)
    state = watch.model.state
    while state.time < END:
        watch.model.run(state.time + PASS)
        if state.time == TOLD:
            send(him, watch.model)
        for man, second in watch.gone:
            watch.look(man, second)
        if state.time % EVERY == 0:
            watch.turn()
    return sorted(watch.faults)


def _sides(name: str) -> list[str]:
    return _change_sides(opponent(name))


def test_every_stored_group_drops_who_is_no_longer_his_before_an_order() -> None:
    with ProcessPoolExecutor(PROCESSES) as pool:
        bad = [line for line in pool.map(_unguarded, names()) if line]
    assert not bad, "\n".join(bad)


def test_nothing_of_ours_reaches_a_man_who_changed_sides_in_a_group() -> None:
    with ProcessPoolExecutor(PROCESSES) as pool:
        faults = [each for found in pool.map(_sides, names()) for each in found]
    assert not faults, f"{len(faults)}\n" + "\n".join(faults[:20])


@pytest.mark.parametrize("entry", BY_HAND, ids=[entry.name for entry in BY_HAND])
def test_a_map_to_play_gives_his_opponent_our_script(entry: Entry) -> None:
    scripted = built([entry]).scenario.player_manager.players[2]  # Gaia, the person, then his opponent.
    assert "(up-set-group " in str(scripted.ai_script)


def _second_wave(how: str) -> int:
    """Take the first wave of the Soga, who waits for it, and give the second in which the next one leaves."""
    him = opponent("yamato-6.2")
    model = Model(him, LEVELS["hard"], Assumptions())
    model.dies = False
    state = model.state
    wave = state.names["wave"]
    send(him, model)
    while not state.groups.get(wave):
        model.run(state.time + PASS)
    first = list(state.groups[wave])
    left = len(state.log)
    for man in first:
        model.convert(man)
        if how == "dead":  # The game itself takes the dead out of a group.
            for groups in (state.groups, state.counted):
                groups[wave] = [each for each in groups[wave] if each is not man]
    while state.time < END:
        model.run(state.time + PASS)
        if any(group == wave and men and not set(men) & set(first) for _, group, men in state.log[left:]):
            return state.time
    return END


def test_the_next_wave_leaves_as_early_after_converts_as_after_the_dead() -> None:
    assert _second_wave("converted") <= _second_wave("dead") + 2 * PASS < END
