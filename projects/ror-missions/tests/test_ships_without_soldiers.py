"""Ships sail although every soldier at home is lost: the guard who is missing is a soldier, and they count ships."""

import pytest
from script_model.kinds import SIEGE, SOLDIERS
from script_model.model import Model
from script_model.opponents import LEVELS, opponent
from script_model.play import END, TOLD, send
from script_model.state import PASS, Assumptions

from ror_missions.sentries import guards_of
from ror_missions.settings import all_settings

SAILING = [
    f"{mission}.{number}"
    for mission, players in all_settings().items()
    for number, his in players.items()
    if his.get("attack", {}).get("how") == "ships" and guards_of(his)
]
LOST = 8 * 60  # From this second on he has no soldier.
LATEST = 6 * 60  # His last wave leaves at most so much earlier than with his soldiers: one pause.


def _waves(name: str, level: str, unmarked: int, *, lost: bool) -> list[tuple[int, int]]:
    him = opponent(name)
    model = Model(him, LEVELS[level], Assumptions(ungrouped=unmarked))
    state = model.state
    while state.time < END:
        model.run(state.time + PASS)
        if state.time == TOLD:
            send(him, model)
        if lost and state.time >= LOST:
            state.men = [man for man in state.men if man.kind not in SOLDIERS | {SIEGE}]
            state.sorted_at = -1
    return [(second, len(men)) for second, group, men in state.log if group == state.names["wave"] and men]


@pytest.mark.parametrize("unmarked", [-2, 0])
@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("name", SAILING)
def test_his_ships_sail_on_when_his_soldiers_are_lost(name: str, level: str, unmarked: int) -> None:
    """`unmarked` is what a man without a mark reads. -2 by F-0052, and 0 as a public list may mean."""
    there = _waves(name, level, unmarked, lost=False)
    if there:
        without = _waves(name, level, unmarked, lost=True)
        assert without
        assert without[-1][0] >= there[-1][0] - LATEST
