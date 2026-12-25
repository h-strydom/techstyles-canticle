"""Says in words what a rule or a cost is."""

from collections.abc import Iterable

from techtree.rules import (
    BY_ITSELF,
    FIRST_CENTER,
    FREE,
    GIVEN,
    MADE,
    RESEARCHED,
    STANDING,
    UPGRADED,
    WITH_ANOTHER,
    Node,
    Rule,
)
from techtree.tree import RESOURCES, Cost, Tree

FORMS = {
    MADE: "made at {place}",
    RESEARCHED: "researched at {place}",
    FREE: "free at {place}",
    UPGRADED: "from {needs}",
    GIVEN: "given for {needs}",
    WITH_ANOTHER: "together with {needs}",
    BY_ITSELF: "by itself after {needs}",
    FIRST_CENTER: "as his first one",
    STANDING: "from the start",
}


def label(tree: Tree, node: Node) -> str:
    """Give the name of a thing or technology, or the makers' name when players never see it."""
    each = tree.technologies[node.number] if node.what == "known" else tree.things[node.number]
    return each.name or f"[{each.inside}]"


def told(tree: Tree, rule: Rule) -> str:
    """Say how something comes, such as "made at the Castle"."""
    place = "villagers" if rule.place == tree.builder else ""
    if not place and rule.place in tree.things:
        place = f"the {label(tree, Node('have', rule.place))}"
    needs = joined(label(tree, node) for node in (*rule.needs, *rule.some)) or "nothing"
    return FORMS[rule.how].format(place=place, needs=needs).replace("made at villagers", "built by villagers")


def joined(names: Iterable[str]) -> str:
    """Write a list the way people do."""
    listed = list(names)
    return listed[0] if len(listed) == 1 else f"{', '.join(listed[:-1])} and {listed[-1]}" if listed else ""


def paid(cost: Cost) -> str:
    """Write a cost, such as "60 food, 75 gold"."""
    named = (
        f"{amount} {RESOURCES[kind] if kind < len(RESOURCES) else f'of resource {kind}'}"
        for kind, amount in cost.items()
    )
    return ", ".join(named) or "nothing"


def not_looked_at(*, with_allies: bool) -> str:
    """Say what an answer leaves out, so that nobody takes silence for "there is nothing"."""
    allies = "what allies give him by their technologies" if with_allies else "what allies give him"
    return f'Not looked at: {allies}, the mode "all technologies", and what triggers do.'
