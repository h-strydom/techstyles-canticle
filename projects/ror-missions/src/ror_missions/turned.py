"""Keeps our orders off whoever has changed sides, for example by a Priest.

A group keeps such a man, and `up-set-group` brings him back into a search, where orders and marks still reach him
(https://airef.github.io/commands/commands-details.html#up-modify-group-flag). So each search that loads a group drops
all who are not the player's, and at the start of each pass a group that holds such a man is made anew without him.
Without that a wave that waits for the last one would wait for him.
"""

import re
from typing import cast

from ror_missions.our_scripts import Rules, in_numbers

FOUND, HAD = 193, 197  # What a search found takes four goals.
LOADS = re.compile(r"^([ \t]*)\(up-set-group 1 c: ([\w-]+)\)\n", re.MULTILINE)


def only_his_own(text: str, player: int) -> str:
    """Give the script with every loaded group cut down to the units of this player."""
    drop = in_numbers(f"(up-remove-objects search-local object-data-player != {player})")
    constants = cast("list[tuple[str, str]]", re.findall(r"\(defconst ([\w-]+) (\d+)\)", text))
    numbers = {name: int(value) for name, value in constants}
    loads = cast("list[tuple[str, str]]", LOADS.findall(text))
    groups = sorted({numbers[name] for _, name in loads})
    if not groups:
        return text
    loaded = LOADS.sub(lambda found: f"{found[0]}{found[1]}{drop}\n", text)
    head, first, rest = loaded.partition("(defrule")  # Before the first rule: the groups are clean for all.
    return f"{head}{_leave(groups, player)}\n\n{first}{rest}"


def _leave(groups: list[int], player: int) -> str:
    """Write the rules that take out of each group whoever is not his any more."""
    rules = Rules()
    rules.constant("gl-own-found", FOUND)
    rules.constant("gl-own-had", HAD)
    drop = f"up-remove-objects search-local object-data-player != {player}"
    rules.rule(["true"], ["set-goal gl-own-found 0", "set-goal gl-own-had 0", "disable-self"])
    for group in groups:
        holds = f"up-group-size c: {group} > 0"
        look = [
            "up-full-reset-search",
            f"up-set-group search-local c: {group}",
            "up-get-search-state gl-own-found",
            "up-modify-goal gl-own-had g:= gl-own-found",
            drop,
            "up-get-search-state gl-own-found",
        ]
        rules.rule([holds], look)
        anew = [f"up-reset-group c: {group}", f"up-create-group 0 0 c: {group}"]
        rules.rule([holds, "up-compare-goal gl-own-found g:!= gl-own-had"], anew)
    return in_numbers("\n".join(rules.lines))
