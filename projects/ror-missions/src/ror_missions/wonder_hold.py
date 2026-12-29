"""Holds the wood of an opponent who is given the price of his Wonder, until he has begun it.

The gift comes once (wonder_price.py). While his order waits for a place, a Farm, a House or a Storage Pit would take
the wood of it. So every other building waits with him, for a limited time, lest a place that is never found stops his
town for good.
"""

import re

from ror_missions.our_scripts import Rules

KEEPS, LETS = 452, 453  # Goals: 1 while he holds the wood, and the second from which he no longer does.
LONGEST = 180  # Seconds from his minute. Every place has had its turn of 30 seconds by then (wonder_sites.py).
_OTHER = re.compile(r"\((?:build |up-build [^()]*? c: )(?!276\b)")  # A building that is no Wonder.


def _free() -> Rules:
    """Start with nothing held. It stands in front, because the rules of the town come before those of the Wonder."""
    rules = Rules()
    rules.constant("gl-wonder-keeps", KEEPS)
    rules.rule(["true"], ["set-goal gl-wonder-keeps 0", "disable-self"])
    return rules


def held(script: str) -> str:
    """Let every rule of the script that builds something else wait while the wood is held."""
    head, *found = script.split("(defrule")
    waits = [
        f"\n    (goal gl-wonder-keeps 0){rule}" if _OTHER.search(rule.partition("=>")[2]) else rule for rule in found
    ]
    return "\n".join([*_free().lines, "", "(defrule".join([head, *waits])])


def holding() -> str:
    """Return the rules that say when. They stand behind general/wonder.per."""
    rules = Rules()
    rules.constant("gl-wonder-lets", LETS)
    rules.rule(
        ["true"],
        [
            "up-modify-goal gl-wonder-lets g:= gl-wonder-at",
            f"up-modify-goal gl-wonder-lets c:+ {LONGEST}",
            "set-goal gl-wonder-keeps 0",
        ],
    )
    rules.rule(
        [
            "goal gl-wonder-told 1",
            "up-compare-goal gl-time g:>= gl-wonder-at",
            "up-compare-goal gl-time g:< gl-wonder-lets",
            "up-compare-goal gl-wonders < 1",
        ],
        ["set-goal gl-wonder-keeps 1"],
    )
    return "\n".join(rules.lines)
