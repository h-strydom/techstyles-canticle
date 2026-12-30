"""Caps the warships of a town with a harbour, on every level, however rich it is.

The person, 2026-12-29: "yellow overbuilds navy". Seen too: 19 Scout Ships and 4 Docks with waves of 3 to 6. He may
own the next wave of ships, its guards, the escort of a landing and a small reserve. Ships of a wave that are out are
his too: they fill the number of the next wave, and only the lost ones are built anew. The ships of a wave at sea are
ordered only shortly before it. What his wood buys beyond that goes to everything else.
"""

import re
from typing import cast

from ror_missions.limits import later_forms
from ror_missions.our_scripts import Rules, in_numbers
from ror_missions.settings import Settings, rome_id
from ror_missions.trickle import SHIPS

RESERVE, ESCORT = 2, 2  # Ships beyond what has a use, and ships that go with a transport.
COUNT, PART, CAP = 100, 103, 124
OUT = 96  # And three more, for the search.
FLEET_SIZE = 39  # `gl-fleet-size` of general/fleet.per, which stands after these rules and may not be named yet.
EACH, MARGIN = 45, 90  # Seconds: for one ship of a wave at two Docks, and to spare.


def _kinds(settings: Settings) -> set[int]:
    """Give every warship that he may train, in all the forms that it can grow into."""
    named = {*settings.get("trains", {})}
    for step in settings.get("army", []):
        named |= {*step.get("trains", {}), *step.get("instead", {})}
    found = {rome_id(name) for name in named & SHIPS}
    return found | {form for kind in found for form in later_forms(kind)}


def _due() -> list[str]:
    """Work out from when the ships of the next wave are wanted: as long before it as his Docks need for them."""
    return [
        "up-modify-goal gl-ships-part g:= gl-wave-size",
        f"up-modify-goal gl-ships-part c:* {EACH}",
        f"up-modify-goal gl-ships-part c:+ {MARGIN}",
        "up-modify-goal gl-ships-part g:+ gl-time",
    ]


def _escort_at_home(rules: Rules) -> None:
    """Let him have the escort of his transport also while a whole wave is out, and no more for it."""
    rules.constant("gl-own-out", OUT)
    out = ["up-full-reset-search", "up-find-local c: warship-class c: 40"]
    out += ["up-remove-objects search-local object-data-group-flag != wave", "up-get-search-state gl-own-out"]
    rules.rule(["true"], out)
    least = ["up-modify-goal gl-own-out g:min gl-largest", f"up-modify-goal gl-own-out c:+ {ESCORT}"]
    rules.rule(["true"], [*least, "up-modify-goal gl-ship-cap g:max gl-own-out"])


def _count(settings: Settings, trained: list[int]) -> str | None:
    """Return the rules that say how many ships he has and may have, or nothing for who has no use of a limit."""
    by_sea = settings.get("attack", {}).get("how") == "ships"
    fleet = "fleet" in settings
    escort = settings.get("landing", {}).get("escort", False)
    if "town" not in settings or not (by_sea or fleet or escort):
        return None
    rules = Rules()
    for name, goal in {"gl-ships": COUNT, "gl-ships-part": PART, "gl-ship-cap": CAP}.items():
        rules.constant(name, goal)
    spare = (settings.get("guards", 0) if by_sea else 0) + (ESCORT if escort else 0) + RESERVE
    wave = "gl-wave-size" if by_sea else str(FLEET_SIZE) if fleet else None
    start = [f"set-goal gl-ship-cap {spare}", "set-goal gl-ships 0"]
    if by_sea:
        rules.rule(["true"], [*start, *_due()])
        rules.rule(["up-compare-goal gl-ships-part g:>= gl-next-wave"], [f"up-modify-goal gl-ship-cap g:+ {wave}"])
    else:
        rules.rule(["true"], [*start, *([f"up-modify-goal gl-ship-cap g:+ {wave}"] if wave else [])])
    if by_sea and escort:
        _escort_at_home(rules)
    for kind in trained:
        rules.rule(
            ["true"],
            [f"up-get-fact unit-type-count-total {kind} gl-ships-part", "up-modify-goal gl-ships g:+ gl-ships-part"],
        )
    return in_numbers("\n".join(rules.lines))


def _transport_first(rules: list[str], place: int) -> None:
    """Move the rule that trains a transport in front of the first warship, which else took the Dock every time."""
    for found, rule in enumerate(rules):
        if found > place and f"(train {rome_id('Light Transport')})" in rule:
            # What stands after the rule, up to the next one, stays where it is.
            end = rule.index("\n)\n") + 3
            rules.insert(place, f"{rule[:end]}\n")
            del rules[found + 1]
            rules[found] += rule[end:]  # To the rule before it, so that no second `(defrule` opens in front of it.
            return


def limited(text: str, settings: Settings) -> str:
    """Write the limit into a script: every rule that trains a warship asks for it first."""
    if "as_in_930" in settings:
        return text
    kinds = _kinds(settings)
    trained = sorted({int(found) for found in cast("list[str]", re.findall(r"\(train (\d+)\)", text))} & kinds)
    if not trained or not (count := _count(settings, trained)):
        return text
    head, *rules = text.split("(defrule")
    first = None
    for place, rule in enumerate(rules):
        found = re.search(r"\(train (\d+)\)", rule)
        if found and int(str(found[1])) in kinds:
            first = place if first is None else first
            facts, arrow, actions = rule.partition("=>")
            facts += "    (up-compare-goal gl-ships g:< gl-ship-cap)\n"
            # A second rule of the same pass counts the ship that this one has ordered.
            actions = actions.replace(found[0], f"{found[0]}\n    (up-modify-goal gl-ships c:+ 1)", 1)
            rules[place] = facts + arrow + actions
    if first is None:
        return text
    if "landing" in settings:
        _transport_first(rules, first)
    # In front of the first of those rules, where the minute of the next wave is known.
    parts = ["", *(f"(defrule{rule}" for rule in rules)]
    parts.insert(first + 1, f"{count}\n\n")
    return head + "".join(parts)
