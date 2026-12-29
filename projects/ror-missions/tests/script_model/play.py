"""Plays 40 minutes of one opponent and writes down what the checks ask about."""

import math
from dataclasses import dataclass, field

from script_model.kinds import SHIPS, SIEGE, SOLDIERS
from script_model.men import UNMARKED, Man, Spot
from script_model.model import Model
from script_model.opponents import LEVELS, Opponent
from script_model.state import PASS, Assumptions

from ror_missions.signals import TOWN, WAR

END = 40 * 60
TOLD = 5 * 60  # The second at which the triggers say that a town stands, a war began or a thing was taken.
COUNTS = (10 * 60, 20 * 60, 30 * 60)
PUT, PUT_OFF = 27 * 60, 20  # One who stands at home is put so many tiles off, and has until the last count.
GUARD_REACH = 16  # Tiles from a place of guards within which a man stands at it, or is on his way to it.
NEAR_ENOUGH = 10  # Tiles. Who is put so near to a place is at it, and nobody calls him.
CALLED_FROM = 25  # Tiles from a post within which he has to be called (guards_home.STRAYED is 30).
CALM_FROM_CAMP = 35  # Tiles from the camp of the person from which on a post has peace.
TOSSED = 4  # So often back and forth in ten minutes is no longer a man who was called home.
CUT_OFF = 70  # Signals from here on say that nobody can walk to the person (cut_off.py). They are not sent.
# The groups that leave home, and those of them that carry their mark from then on.
AWAY = ("wave", "raid", "raid-two", "landing")
MARKED_AFTER = 3 * PASS


@dataclass(frozen=True)
class Left:
    second: int
    group: str
    size: int


@dataclass
class Record:
    left: list[Left] = field(default_factory=list)
    at_home: list[tuple[int, int, int]] = field(default_factory=list)  # Minute, at a place of guards, alive.
    not_called: str = ""
    heroes: list[str] = field(default_factory=list)
    unmarked: list[str] = field(default_factory=list)
    crossed: list[str] = field(default_factory=list)
    unknown: set[str] = field(default_factory=set)
    tossed: list[str] = field(default_factory=list)
    spare: bool = False  # At the end he still has enough men for another group.


def send(opponent: Opponent, model: Model) -> None:
    """Say what the triggers of his mission say: a town stands, a war began, a thing was taken."""
    model.state.signals |= _signals(opponent)
    _take(opponent, model)


def play(opponent: Opponent, level: str, assumed: Assumptions, *, told: bool = True, end: int = END) -> Record:
    model = Model(opponent, LEVELS[level], assumed)
    state, record = model.state, Record()
    groups = {state.names[group]: group for group in AWAY if group in state.names}
    marks: list[tuple[int, str, list[Man]]] = []
    put: Man | None = None
    seen = 0
    while state.time < end:
        model.run(state.time + PASS)
        if told and state.time == TOLD:
            send(opponent, model)
        for second, number, men in state.log[seen:]:
            joined = men and all(man.flag == number for man in men)  # A wave made anew of those out (following.py).
            if (group := groups.get(number)) and (men or group.startswith("raid")) and not (group == "wave" and joined):
                record.left.append(Left(second, group, len(men)))
                marks.append((second + MARKED_AFTER, group, men))
                record.heroes += [f"{man.name} in a {group}" for man in men if man.unit in opponent.heroes]
        seen = len(state.log)
        while marks and marks[0][0] <= state.time:
            record.unmarked += _unmarked(model, *marks.pop(0)[1:])
        if state.time == PUT and opponent.settings.get("guards") and opponent.rung:
            put = _put_off(opponent, model)
        if state.time in COUNTS:
            record.at_home.append(_count(opponent, model))
        if state.time == COUNTS[-1] and put:
            record.not_called = _not_called(model, put)
    record.crossed, record.unknown = state.crossed, state.unknown
    record.spare = _can_send(opponent, model)
    most = state.tossed.most_common(1)
    record.tossed = [f"a {who.rsplit(' ', 1)[0]} {times} times" for who, times in most if times >= TOSSED]
    return record


def _signals(opponent: Opponent) -> set[int]:
    waits_for_war = opponent.settings.get("attack", {}).get("after") == "war"
    listened = {
        int(word)
        for line in opponent.text.splitlines()
        if "(event-detected trigger " in line
        for word in [line.split()[-1].rstrip(")")]
    }
    return {each for each in listened if each < CUT_OFF and (waits_for_war or not WAR <= each < WAR + TOWN)}


def _take(opponent: Opponent, model: Model) -> None:
    """Take from him the thing that he follows, as the person did."""
    if thing := opponent.settings.get("attack", {}).get("follows"):
        model.state.men = [man for man in model.state.men if man.name != thing]
        model.state.sorted_at = -1


def _can_send(opponent: Opponent, model: Model) -> bool:
    kinds = {SHIPS} if opponent.settings.get("attack", {}).get("how") == "ships" else SOLDIERS | {SIEGE}
    state = model.state
    smallest = state.goals.get(state.names.get("gl-smallest", -1), 1)
    over = {state.names[group] for group in ("landed", "errand") if group in state.names}  # A ship took them.
    here = sum(man.kind in kinds and man.flag not in over and not man.aboard for man in state.men)
    guards = max(opponent.settings.get("guards", 0), opponent.settings.get("landing", {}).get("guards", 0))
    return here - guards >= max(smallest, 1)


def _unmarked(model: Model, group: str, men: list[Man]) -> list[str]:
    alive = set(model.state.men)
    bare = sum(man in alive and man.flag == UNMARKED for man in men)
    return [f"{bare} of a {group} at {model.state.time} s have no mark"] if bare else []


def _places(opponent: Opponent) -> list[Spot]:
    """Give the places where one of his guards may rightly be: what he guards, or else any of his posts."""
    return [opponent.thing] if opponent.thing else opponent.posts


def _away(model: Model) -> set[Man]:
    names = model.state.names
    return {man for group in AWAY if group in names for man in model.state.groups.get(names[group], [])}


def _count(opponent: Opponent, model: Model) -> tuple[int, int, int]:
    soldiers = [man for man in model.state.men if man.kind in SOLDIERS and man.unit not in opponent.heroes]
    away, places = _away(model), _places(opponent)
    home = sum(
        man not in away and any(math.dist(man.to or man.at, place) <= GUARD_REACH for place in places)
        for man in soldiers
    )
    return model.state.time // 60, home, len(soldiers)


def _put_off(opponent: Opponent, model: Model) -> Man | None:
    """Put the one who stands nearest to a place of guards away from all of them."""
    away, places = _away(model), [*opponent.posts, *_places(opponent)]
    camp, free = model.state.camp, {UNMARKED, model.state.names.get("guard", UNMARKED)}
    home = [
        man
        for man in model.state.men
        if man.kind in SOLDIERS
        and man not in away
        and not man.aboard
        and man.flag in free
        # A post beside the camp of the person has an enemy near, so nobody is called to it.
        and not (camp and math.dist(man.at, camp) < CALM_FROM_CAMP)
    ]
    if not home:
        return None

    def far(spot: Spot) -> float:
        return min(math.dist(spot, place) for place in places)

    man = min(home, key=lambda each: far(each.at))
    spots = [(man.x + x, man.y + y) for x, y in ((PUT_OFF, 0), (-PUT_OFF, 0), (0, PUT_OFF), (0, -PUT_OFF))]
    on_map = [(x, y) for x, y in spots if x >= 0 and y >= 0]
    man.x, man.y = spot = max(on_map, key=far)
    if far(spot) < NEAR_ENOUGH or min(math.dist(spot, post) for post in opponent.rung) > CALLED_FROM:
        return None
    man.to = None
    return man


def _not_called(model: Model, man: Man) -> str:
    """Say when nobody has told him anything since he was put off. Where else an order leads, other checks judge."""
    order = model.state.orders.get(man.number)
    if man not in model.state.men or (order and order.pass_of > PUT):
        return ""
    return f"a {man.name} put {PUT_OFF} tiles off at {PUT // 60} min gets no order"
