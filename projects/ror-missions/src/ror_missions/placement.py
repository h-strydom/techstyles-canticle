"""Clears a building order that the game cannot place (F-0049).

It keeps such an order for ever, and `can-build` of that kind is false for as long, so a town gets no further House.
`up-reset-placement` takes the order away, and the rule that gave it gives it again. Only an order that has waited
`PATIENCE` seconds in one piece is taken away.

It does not find a place for the building. In the game it gave one House more, and then none again.
"""

import re
from collections.abc import Sequence

from ror_missions.our_scripts import Rules

PATIENCE = 30
HUNG = 199  # The goal that holds how long one has waited.
SINCE = 200  # From here on one goal for each kind: the last second at which nothing of it waited.
# Every kind of building that our scripts order, so that a goal means the same kind in every script.
KINDS = (12, 45, 49, 50, 68, 70, 79, 84, 87, 101, 103, 104, 109, 209, 276, 562)


def clearing(script: str, *, before: str = "", only: Sequence[str] = ()) -> str:
    """Return the rules for every kind of building that the script orders. They need `gl-time`.

    A part behind another one gives that one as `before`, whose kinds are cleared already, and in `only` what has to
    hold before its own rules run.
    """
    names = {str(found[1]): str(found[2]) for found in re.finditer(r"\(defconst (\S+) (\d+)\)", script)}
    orders = (str(found[1]) for found in re.finditer(r"\((?:build|up-build [^()]*? c:) ([\w-]+)\)", script))
    ordered = {int(names.get(kind, kind)) for kind in orders}
    kinds = sorted(kind for kind in ordered if f"(defconst gl-placing-{kind} " not in before)
    if not kinds:
        return ""
    rules = Rules()
    if "(defconst gl-hung " not in before:
        rules.constant("gl-hung", HUNG)
    for kind in kinds:
        since, waits = f"gl-placing-{kind}", f"up-pending-placement c: {kind}"
        rules.constant(since, SINCE + KINDS.index(kind))  # A new kind belongs in KINDS.
        rules.rule([*only, f"not ({waits})"], [f"up-modify-goal {since} g:= gl-time"])
        rules.rule([*only, "true"], ["up-modify-goal gl-hung g:= gl-time", f"up-modify-goal gl-hung g:- {since}"])
        rules.rule(
            [*only, waits, f"up-compare-goal gl-hung c:>= {PATIENCE}"],
            [f"up-reset-placement c: {kind}", f"up-modify-goal {since} g:= gl-time"],
        )
    return "\n".join(rules.lines).strip("\n") + "\n"
