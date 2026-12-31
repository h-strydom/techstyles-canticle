"""Which things and technologies cost which resource, so that no effect makes cheaper what costs nothing.

`data/costs.json` is made from the technology tree by `python -m crucible.civs costs`.
"""

import json

from crucible.civs.load import CLASS, Catalogue
from crucible.civs.model import Effect
from techtree.tree import RESOURCES, Tree


def table(tree: Tree, catalogue: Catalogue) -> str:
    """Give the file: for each resource, the names of our tables that cost it."""
    kinds = (
        ("things", catalogue.things, tree.things),
        ("technologies", catalogue.technologies, tree.technologies),
    )
    lines: list[str] = []
    for kind, names, known in kinds:
        rows: list[str] = []
        for number, resource in enumerate(RESOURCES):
            found = sorted(
                name
                for name, numbers in names.items()
                if any(n in known and known[n].cost.get(number) for n in numbers)
            )
            rows.append(f"  {json.dumps(resource)}: {json.dumps(found)}")
        lines.append(f" {json.dumps(kind)}: {{\n" + ",\n".join(rows) + "\n }")
    return "{\n" + ",\n".join(lines) + "\n}\n"


def discounted(catalogue: Catalogue) -> set[tuple[str, str]]:
    """Name each resource and thing of which some piece takes a fixed amount from the price."""
    return {
        (each.stat.removesuffix("_cost"), name)
        for piece in catalogue.pieces.values()
        for effects in piece.versions.values()
        for each in effects
        if each.do == "add" and each.stat.endswith("_cost") and (each.value or 0) < 0
        for name in each.on
    }


def prices(tree: Tree, catalogue: Catalogue) -> str:
    """Give the file of prices: for each resource, what the things cost that a fixed discount names."""
    found: dict[str, dict[str, int]] = {}
    for resource, name in sorted(discounted(catalogue)):
        known = [
            tree.things[n].cost.get(RESOURCES.index(resource))
            for n in catalogue.things.get(name, ())
            if n in tree.things
        ]
        if amounts := [each for each in known if each]:
            found.setdefault(resource, {})[name] = min(amounts)
    return json.dumps(found, indent=1) + "\n"


def bases(tree: Tree) -> str:
    """Give the file of what every thing and technology costs, by its number. No sum of discounts goes past a part
    of it (`give/floor.py`).
    """
    lines: list[str] = []
    for kind, known in (("things", tree.things), ("technologies", tree.technologies)):
        rows = [
            f"  {json.dumps(resource)}: "
            + json.dumps({str(n): known[n].cost[number] for n in sorted(known) if known[n].cost.get(number)})
            for number, resource in enumerate(RESOURCES)
        ]
        lines.append(f" {json.dumps(kind)}: {{\n" + ",\n".join(rows) + "\n }")
    return "{\n" + ",\n".join(lines) + "\n}\n"


def _named(catalogue: Catalogue, targets: tuple[str, ...], kind: str) -> set[str] | None:
    """Write out targets as names, or give None for a class of the game or a list by a rule."""
    found: set[str] = set()
    for target in targets:
        if target.startswith(CLASS):
            return None
        if not target.startswith("@"):
            found.add(target)
            continue
        group = catalogue.groups[target[1:]]
        if group.every:
            return None
        found.update(group.things if kind == "things" else group.technologies)
    return found


def changes_nothing(catalogue: Catalogue, effect: Effect) -> bool:
    """Say whether an effect makes a price smaller or larger by a share where all that it names costs nothing."""
    if effect.do == "times" and effect.stat.endswith("_cost"):
        kind, targets, but = "things", effect.on, effect.but
        resources: tuple[str, ...] = (effect.stat.removesuffix("_cost"),)
    elif effect.do == "techs_cost":
        kind, targets, but = "technologies", effect.technologies, effect.but_technologies
        resources = effect.resources or RESOURCES
    else:
        return False
    named, skipped = _named(catalogue, targets, kind), _named(catalogue, but, kind)
    if named is None or skipped is None:
        return False
    costing = catalogue.costs.get(kind, {})
    return not any((named - skipped) & set(costing.get(each, ())) for each in resources)
