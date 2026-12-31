"""A test of its own: several ways of having soldiers strike a closed wall, side by side (#4335).

In the game no blow fell on a wall under the orders of breach.per. Each attacker here has six Hoplites, a closed square
of Small Wall with a House in it, and one way of giving the order, which his name says. Nothing here goes into a
mission. The wall that falls, and the chat, say which way strikes.
"""

from dataclasses import dataclass
from pathlib import Path

from ror_missions.our_scripts import in_numbers, script
from ror_missions.settings import rome_id
from scenarios.library import Scenario, saved
from scenarios.rome import Seat, Spot, for_rome, place

SIZE, SIDE, MEN = 72, 8, 6
CELLS = [(x, y) for y in (4, 28, 52) for x in (2, 26, 50)]
NAME = "canticle-walled-ways.aoe2scenario"
# The strategic numbers of an opponent of the missions about whoever hits him (start.per).
AS_MISSIONS = (
    "(set-strategic-number sn-percent-enemy-sighted-response 100)",
    "(set-strategic-number sn-enemy-sighted-response-distance 25)",
)
CALM = (
    "(set-strategic-number sn-percent-enemy-sighted-response 0)",
    "(set-strategic-number sn-enemy-sighted-response-distance 0)",
)
# By number: a name that the game does not know would stop the whole script.
WALLS_TARGETED = "(set-strategic-number 262 1)"  # sn-wall-targeting-mode
NO_DEFEND_GROUPS = "(set-strategic-number 277 1)"  # sn-disable-defend-groups
HIT = "up-target-objects 1 action-default -1 -1"
WALK = "up-target-point gl-house-x action-attack-move -1 -1"


@dataclass(frozen=True)
class Way:
    name: str
    settings: tuple[str, ...] = AS_MISSIONS
    order: str = HIT
    once: bool = False
    shot: bool = False  # An archer of yours stands behind the wall and shoots at them.


WAYS = (
    Way("1 hit"),  # As the missions order it.
    Way("2 once", once=True),
    Way("3 wallsn", (*AS_MISSIONS, WALLS_TARGETED)),
    Way("4 walk", (*AS_MISSIONS, WALLS_TARGETED), order=WALK),
    Way("5 nodefend", (*AS_MISSIONS, NO_DEFEND_GROUPS)),
    Way("6 shot", shot=True),
    Way("7 shotcalm", CALM, shot=True),
)


def _order(way: Way) -> str:
    facts = ["timer-triggered 1", "goal gl-step 2", "up-compare-goal gl-found-others > 0"]
    facts += ["goal gl-told 0"] if way.once else []
    facts += ["up-set-target-object search-remote c: 0"]
    actions = [way.order, "set-goal gl-told 1"]
    lines = ["(defrule", *(f"    ({each})" for each in facts), "=>", *(f"    ({each})" for each in actions), ")"]
    return "\n".join(lines)


def script_of_way(way: Way, house: tuple[int, int]) -> str:
    """Give the script of one attacker, whose House stands there."""
    constants = [f"(defconst house-x {house[0]})", f"(defconst house-y {house[1]})"]
    rules = ["(defrule", "    (true)", "=>", *(f"    {each}" for each in way.settings), "    (disable-self)", ")"]
    text = script("walled-way").replace("; settings\n", "\n".join(rules) + "\n")
    text = text.replace("; order\n", _order(way) + "\n")
    # Two names of the public list that the game is not known to have: by number.
    text = text.replace("object-data-target-id g:", "23 g:").replace("!= actionid-attack", "!= 600")
    return in_numbers("\n".join(constants) + "\n" + text)


def _wall(left: int, top: int) -> list[tuple[int, int]]:
    right, bottom = left + SIDE, top + SIDE
    found = [(x, y) for x in range(left, right + 1) for y in (top, bottom)]
    return found + [(x, y) for y in range(top + 1, bottom) for x in (left, right)]


def built() -> Scenario:
    numbers = range(2, 2 + len(WAYS))
    friends = [(one, other) for one in numbers for other in numbers if one < other]
    seats = [Seat("You", "EGYPTIAN-CIV", human=True, age=1)]
    for way, (x, y) in zip(WAYS, CELLS, strict=False):
        house = (x + SIDE + 4, y + SIDE // 2)
        seats.append(Seat(way.name, "GREEK-CIV", script=script_of_way(way, house), age=2))
    scenario = for_rome(SIZE, seats, friends)
    for number, (way, (x, y)) in enumerate(zip(WAYS, CELLS, strict=False), start=2):
        left = x + 8
        for wall_x, wall_y in _wall(left, y):
            _ = place(scenario, 1, rome_id("Small Wall"), Spot(wall_x + 0.5, wall_y + 0.5))
        _ = place(scenario, 1, rome_id("House"), Spot(left + SIDE // 2, y + SIDE // 2))
        for step in range(MEN):
            _ = place(scenario, number, rome_id("Hoplite"), Spot(x + 2.5, y + 1.5 + step))
        if way.shot:
            _ = place(scenario, 1, rome_id("Bowman"), Spot(left + 2.5, y + SIDE // 2 + 0.5))
    return scenario


def save(folder: Path) -> Path:
    """Save the map. It never writes over a file.

    Raises:
        FileExistsError: the file is there already.
    """
    target = folder / NAME
    if target.exists():
        raise FileExistsError(f"{target} exists already. Remove it, or name another folder.")
    folder.mkdir(parents=True, exist_ok=True)
    saved(built(), target)
    return target
