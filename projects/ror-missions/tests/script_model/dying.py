"""A wave whose men are all dead one pass after their pick (review of 80066c0: nobody was sent ever after)."""

from script_model.model import Model
from script_model.opponents import LEVELS, opponent
from script_model.play import END, TOLD, send
from script_model.state import PASS, Assumptions

LATER = 3  # So many passes after the death the script has to know that nobody left.


def still_says_left(name: str) -> str:
    """Give the name of an opponent whose script goes on to say that a wave is leaving, and else nothing."""
    him = opponent(name)
    if "attack" not in him.settings:
        return ""
    model = Model(him, LEVELS["hard"], Assumptions())
    state = model.state
    wave, seen = state.names.get("wave"), 0
    while state.time < END:
        model.run(state.time + PASS)
        if state.time == TOLD:
            send(him, model)
        picked = {man for _, group, men in state.log[seen:] if group == wave for man in men}
        seen = len(state.log)
        if picked:
            state.men = [man for man in state.men if man not in picked]
            state.groups = {group: [man for man in men if man not in picked] for group, men in state.groups.items()}
            state.sorted_at = -1
            model.run(state.time + LATER * PASS)
            return name if state.goal(state.names["gl-left"]) else ""
    return ""
