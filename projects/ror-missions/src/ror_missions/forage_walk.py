"""The walk that looks for food (forage.py): one villager, or two when many stand idle, round the town.

A new place comes when those who walk stand still, or after a time, reached or not: one in water, in a wood or behind a
cliff only costs that (in the game one man stood at the water for the rest of the match, #4353). The second walker takes
the place that lies opposite.
"""

from itertools import product

from ror_missions.our_scripts import Rules

RINGS = (14, 22, 30, 38)  # Tiles from home. A villager sees 4 tiles, so the rings leave no gap.
WAYS = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))
# Seconds for one place at the most. With 25 he chased places that he never reached: the outer rings stayed unwalked.
EACH = 40
SETTLE = 3  # So long after an order a man who stands has not merely not started.
MANY = 4  # With so many idle, two walk.
# A group of a landing, which no town that forages has.
GROUP = 4
SLANT = 0.707  # Of the way to a place between two sides.


def places(home: tuple[int, int], size: int) -> list[tuple[int, int]]:
    """Give the places to look around, ring by ring, those on the map alone."""
    found = list[tuple[int, int]]()
    for far, (x, y) in product(RINGS, WAYS):
        part = SLANT if x and y else 1
        found.append((home[0] + round(far * part) * x, home[1] + round(far * part) * y))
    return [(x, y) for x, y in found if 0 <= x < size and 0 <= y < size]


def _orders(rules: Rules, spots: list[tuple[int, int]], size: int) -> None:
    """Send those who walk. It stands in front of the choice, so that a pass lies between: then the group counts."""
    due = ["goal gl-forage-walking 2"]
    for turn, (x, y) in enumerate(spots):
        there = [f"set-goal gl-forage-x {x}", f"set-goal gl-forage-y {y}"]
        rules.rule([*due, f"goal gl-forage-turn {turn}"], there)
    group = ["up-full-reset-search", f"up-set-group search-local c: {GROUP}"]
    first = "up-remove-objects search-local object-data-index c:>= 1"
    rules.rule(due, [*group, first, "up-target-point gl-forage-x action-move -1 -1"])
    for axis, home in (("x", "gl-home-x"), ("y", "gl-home-y")):
        other = f"gl-forage-spot-{axis}"
        twice = [f"up-modify-goal {other} g:= {home}", f"up-modify-goal {other} c:* 2"]
        rules.rule(due, [*twice, f"up-modify-goal {other} g:- gl-forage-{axis}"])
        rules.rule([*due, f"up-compare-goal {other} c:< 0"], [f"set-goal {other} 0"])
        rules.rule([*due, f"up-compare-goal {other} c:>= {size}"], [f"set-goal {other} {size - 1}"])
    second = "up-remove-objects search-local object-data-index c:< 1"
    rules.rule(due, [*group, second, "up-target-point gl-forage-spot-x action-move -1 -1"])
    rules.rule(
        due,
        [
            "set-goal gl-forage-walking 1",
            "up-modify-goal gl-forage-turn c:+ 1",
            f"up-modify-goal gl-forage-turn c:mod {len(spots)}",
            "up-modify-goal gl-forage-walk g:= gl-time",
            f"up-modify-goal gl-forage-walk c:+ {EACH}",
        ],
    )


def _arrived(rules: Rules) -> None:
    """Give the place up at once when all who walk stand: they are there, or cannot get on."""
    settled = ["up-modify-goal gl-forage-idle g:= gl-forage-walk", f"up-modify-goal gl-forage-idle c:- {EACH - SETTLE}"]
    rules.rule(["goal gl-forage-walking 1"], settled)
    due = ["goal gl-forage-walking 1", "up-compare-goal gl-time g:>= gl-forage-idle"]
    standing = [f"up-set-group search-local c: {GROUP}", "up-remove-objects search-local object-data-action != -1"]
    rules.rule(due, ["up-full-reset-search", *standing, "up-get-search-state gl-found"])
    every = ["up-compare-goal gl-found c:> 0", "up-compare-goal gl-found g:>= gl-forage-have"]
    rules.rule([*due, *every], ["up-modify-goal gl-forage-walk g:= gl-time"])


def _choice(rules: Rules) -> None:
    """Choose who walks: whoever walked before goes on, and idle villagers come first."""
    due = ["goal gl-forage-walking 1", "up-compare-goal gl-time g:>= gl-forage-walk"]
    everybody = ["up-full-reset-search", "up-find-local c: villager-class c: 40"]
    idle = [*everybody, "up-remove-objects search-local object-data-action != -1"]
    count = "up-get-search-state gl-found"
    group = ["up-full-reset-search", f"up-set-group search-local c: {GROUP}", count]
    rules.rule(due, [*group, "up-modify-goal gl-forage-have g:= gl-found"])
    rules.rule(due, [*idle, count, "up-modify-goal gl-forage-idle g:= gl-found"])
    make = f"up-create-group 0 0 c: {GROUP}"
    for wanted, fewest in ((1, 1), (2, MANY)):
        lacks = [f"up-compare-goal gl-forage-have c:< {wanted}", f"up-compare-goal gl-forage-idle c:>= {fewest}"]
        only = f"up-remove-objects search-local object-data-index c:>= {wanted}"
        rules.rule([*due, *lacks], [*idle, only, make])
    nobody = ["up-compare-goal gl-forage-have c:< 1", "up-compare-goal gl-forage-idle c:< 1"]
    rules.rule([*due, *nobody], ["up-full-reset-search", "up-find-local c: villager-class c: 1", make])
    rules.rule(due, ["set-goal gl-forage-walking 2"])  # Ordered in the next pass.


def walk(rules: Rules, home: tuple[int, int], size: int) -> None:
    _orders(rules, places(home, size), size)
    _arrived(rules)
    _choice(rules)
