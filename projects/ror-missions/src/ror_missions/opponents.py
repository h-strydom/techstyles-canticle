"""Writes the AI script of an opponent: our general opponent, with the settings of his mission in front.

opponents.json holds the settings for Moderate, taken from the rules documents. The other levels follow the general
table there ("Difficulty"), and an opponent may have numbers of his own for a level. Whoever is not in the file stands
still. Every number that the documents do not name is our own first guess.
"""

import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from functools import cache
from importlib.resources import files
from typing import TypedDict, cast

from ror_missions.camps import camps
from ror_missions.changes import wakes
from ror_missions.conversion import kinds, left_out, new_object
from ror_missions.cursor import UnreadableError
from ror_missions.goals import PERSONS
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.our_scripts import in_numbers, script

# The commands count levels backwards: 4 is the easiest and -1 the hardest of all.
LEVELS = {"standard": "difficulty >= 3", "moderate": "difficulty == 2", "hard": "difficulty <= 1"}
MINUTE = 60
# These have names of their own, because the originals do not hold them on every map.
RESEARCHES = {
    **{"Battle Axe": 63, "Wheel": 28, "Woodworking": 107, "Domestication": 81, "Gold Mining": 108, "Toolworking": 46},
    **{"Tool Age": 101, "Bronze Age": 102, "Iron Age": 103, "Leather Armor for Infantry": 40, "Improved Bow": 56},
}
AGES = ("Tool Age", "Bronze Age", "Iron Age")
TARGETS = {
    "towers": ("tower-class",),
    "houses": tuple(str(kind) for kind in (70, 463, 464, 465)),
    "villagers": ("villager-class",),
    "buildings": ("building-class",),
}
FIRST_VILLAGERS = 7  # So many come before everything else.
TOWER = 10  # Mounted archers want no target so near to a tower, in tiles.
SAVES = 4 * MINUTE  # So long before a wave its soldiers come before more villagers.
GOALS_OF_COUNTS = 50  # The numbers of the goals from 51 on.
GUARDS_WITHIN = 12  # So far those go who guard a thing, in tiles. All others go 25.
EVERYBODY = 40  # The largest number for a search.
NOBODY = -1  # No unit has this id.
RESOURCES = ("food", "wood", "gold", "stone")


class _Attack(TypedDict, total=False):
    first: float  # Minutes on the timer of the game, as all times.
    pause: float
    size: list[int]  # The first wave and the largest.
    grows: int
    at: list[str]
    how: str
    siege: int
    waits: bool  # He attacks nobody before he has seen a target.
    follows: str  # He stays at home until the person has this thing of his. Then all of his soldiers go for it.
    avoids: list[int]  # A place on the map and a distance in tiles. No target lies there.


class _Town(TypedDict, total=False):
    villagers: int
    gather: list[int]  # Percent of the villagers for food, wood, gold and stone.
    builds: dict[str, int]
    ages: dict[str, float]


class Settings(TypedDict, total=False):
    """What opponents.json says of one opponent."""

    town: _Town
    trains: dict[str, int]
    researches: list[str]
    guards: int
    attack: _Attack
    levels: dict[str, _Attack]


@dataclass(frozen=True)
class _Level:
    """The numbers of one level, by the general table of the rules."""

    villagers: float
    minutes: float
    size: float
    ages_later: float


SHARES = {
    "standard": _Level(villagers=2 / 3, minutes=1.5, size=2 / 3, ages_later=3),
    "moderate": _Level(villagers=1, minutes=1, size=1, ages_later=0),
    "hard": _Level(villagers=1.5, minutes=0.75, size=4 / 3, ages_later=-60),  # As soon as he can.
}


@cache
def all_settings() -> dict[str, dict[str, Settings]]:
    text = files("ror_missions").joinpath("opponents.json").read_text(encoding="utf-8")
    return cast("dict[str, dict[str, Settings]]", json.loads(text))


@cache
def _ids() -> dict[str, int]:
    """Say which id a thing of the original has in Return of Rome. A building has that of its first form."""
    return {object_name(kind): new_object(kind) for kind in reversed(kinds()) if not left_out(kind)}


def rome_id(name: str) -> int:
    if name not in _ids():
        raise UnreadableError(f"opponents.json names `{name}`, and we do not know it.")
    return _ids()[name]


@dataclass
class _Rules:
    lines: list[str] = field(default_factory=list)

    def rule(self, facts: list[str], actions: list[str]) -> None:
        self.lines += ["", "(defrule", *(f"    ({fact})" for fact in facts), "=>"]
        self.lines += [*(f"    ({action})" for action in actions), ")"]

    def constant(self, name: str, value: int) -> None:
        self.lines.append(f"(defconst {name} {value})")


def _rounded(value: float) -> int:
    return max(1, round(value))


def _attack_on(level: str, settings: Settings) -> _Attack:
    """Return the attack with the numbers of a level. What the opponent has for it himself comes first."""
    attack, share = settings.get("attack", {}), SHARES[level]
    if "follows" in attack:
        return {**attack, "size": [EVERYBODY, EVERYBODY]}
    first, last = attack.get("size", [1, 1])
    general = _Attack(
        first=attack.get("first", 0) * share.minutes,
        pause=attack.get("pause", 5) * share.minutes,
        size=[_rounded(first * share.size), _rounded(last * share.size)],
    )
    return {**attack, **general, **settings.get("levels", {}).get(level, {})}


def _numbers(level: str, settings: Settings) -> dict[str, int]:
    """Give every number that a level changes, under the name of its goal in the script."""
    share, town, attack = SHARES[level], settings.get("town", {}), _attack_on(level, settings)
    villagers = _rounded(town.get("villagers", 0) * share.villagers)
    size = attack.get("size", [1, 1])
    soldiers = [_rounded(number * share.size) for number in settings.get("trains", {}).values()]
    return {
        "gl-villagers-wanted": villagers,
        "gl-farms-wanted": villagers // 3,
        **{f"gl-wanted-{place}": number for place, number in enumerate(soldiers, start=1)},
        "gl-first": round(attack.get("first", 0) * MINUTE),
        "gl-pause": round(attack.get("pause", 0) * MINUTE),
        "gl-wave-size": size[0],
        "gl-largest": size[1],
        "gl-smallest": 1 if "follows" in attack else size[0],
        "gl-siege": attack.get("siege", 0),
        **{
            f"gl-{age.lower().replace(' ', '-')}": max(0, round((minute + share.ages_later) * MINUTE))
            for age, minute in town.get("ages", {}).items()
        },
    }


def _by_level(rules: _Rules, settings: Settings) -> None:
    numbers = {level: _numbers(level, settings) for level in LEVELS}
    for number, name in enumerate(numbers["moderate"], start=11):
        rules.constant(name, number)
    for level, fact in LEVELS.items():
        rules.rule([fact], [*(f"set-goal {name} {value}" for name, value in numbers[level].items()), "disable-self"])


def _saving(rules: _Rules, settings: Settings) -> None:
    """Stop the villagers for what cannot wait: what the soldiers need first, and the soldiers of the next wave."""
    enough = f"up-compare-goal gl-villagers >= {FIRST_VILLAGERS}"
    for name in settings.get("researches", [])[:1]:
        rules.rule([enough, f"can-research {RESEARCHES[name]}"], [f"research {RESEARCHES[name]}"])
        rules.rule(
            [enough, f"up-research-status c: {RESEARCHES[name]} == research-available"],
            ["set-goal gl-saving 1", "set-goal gl-holding 1"],
        )
    if "attack" in settings:
        rules.rule(
            [
                enough,
                "up-compare-goal gl-time g:> gl-saves-from",
                "up-compare-goal gl-time g:<= gl-next-wave",
                "up-compare-goal gl-ready g:< gl-wave-size",
            ],
            ["set-goal gl-saving 1"],
        )


def _town(rules: _Rules, town: _Town) -> None:
    shares = [
        f"set-strategic-number sn-{name}-gatherer-percentage {part}"
        for name, part in zip(RESOURCES, town.get("gather", [100, 0, 0, 0]), strict=True)
    ]
    rules.rule(["true"], [*shares, "disable-self"])
    for name, number in town.get("builds", {}).items():
        kind = rome_id(name)
        rules.rule([f"building-type-count-total {kind} < {number}", f"can-build {kind}"], [f"build {kind}"])
    for age in town.get("ages", {}):
        when = f"up-compare-goal gl-time g:>= gl-{age.lower().replace(' ', '-')}"
        rules.rule([when, f"can-research {RESEARCHES[age]}"], [f"research {RESEARCHES[age]}"])


def _army(rules: _Rules, settings: Settings) -> None:
    """Train up to a number of each kind. A town that is not attacked has its first villagers before its soldiers."""
    for name in settings.get("researches", []):
        rules.rule([f"can-research {RESEARCHES[name]}"], [f"research {RESEARCHES[name]}"])
    ready = (
        [
            "or (up-compare-goal gl-villagers >= 6) (town-under-attack)",
            "or (goal gl-holding 0) (town-under-attack)",
        ]
        if "town" in settings
        else []
    )
    for place, name in enumerate(settings.get("trains", {}), start=1):
        kind = rome_id(name)
        rules.constant(f"gl-count-{place}", GOALS_OF_COUNTS + place)
        rules.rule(["true"], [f"up-get-fact unit-type-count-total {kind} gl-count-{place}"])
        rules.rule(
            [*ready, f"up-compare-goal gl-count-{place} g:< gl-wanted-{place}", f"can-train {kind}"], [f"train {kind}"]
        )


def _found(settings: Settings, each: str) -> list[str]:
    """Find our soldiers who may leave. Priests, heroes, scouts and ships stay at home."""
    skirmish = settings.get("attack", {}).get("how") == "skirmish"
    rest = () if skirmish else ("cavalry-class", "infantry-class", "archery-class", "slinger-class")
    if "follows" in settings.get("attack", {}):
        rest += ("monastery-class",)
    return [
        "up-full-reset-search",
        *(["up-find-local c: siege-weapon-class g: gl-siege"] if settings.get("attack", {}).get("siege") else []),
        *(f"up-find-local c: {kind} {each}" for kind in ("cavalry-archer-class", *rest)),
        "up-remove-objects search-local object-data-type == hero",
    ]


def _ready(rules: _Rules, player: Player, settings: Settings) -> None:
    """Count who can leave: all of them but the guards. Mounted archers go alone, and all others are the guards."""
    heroes = sorted({new_object(thing.kind) for thing in player.objects if object_name(thing.kind) in PERSONS})
    if len(heroes) > 1:
        raise UnreadableError(f"{player.name} has {len(heroes)} heroes, and the script keeps one at home.")
    rules.constant("hero", heroes[0] if heroes else NOBODY)
    guards = 0 if settings.get("attack", {}).get("how") == "skirmish" else settings.get("guards", 0)
    rules.rule(
        ["true"],
        [
            *_found(settings, "c: 40"),
            "up-get-search-state gl-found",
            "up-modify-goal gl-ready g:= gl-found",
            f"up-modify-goal gl-ready c:- {guards}",
        ],
    )
    rules.rule(["true"], ["up-modify-goal gl-next-wave g:= gl-first", "disable-self"])
    rules.rule(
        ["true"],
        [
            "up-modify-goal gl-saves-from g:= gl-next-wave",
            f"up-modify-goal gl-saves-from c:- {SAVES}",
            "up-modify-goal gl-late g:= gl-next-wave",
            "up-modify-goal gl-late g:+ gl-pause",
        ],
    )


def _camp(original: Original) -> tuple[int, int]:
    """Give the tile in the middle of the largest camp of the person. A wave goes there before it has seen anybody."""
    things = max(camps(original.players[0].objects), key=len)
    middle = min(
        things,
        key=lambda thing: sum(abs(thing.x - other.x) + abs(thing.y - other.y) for other in things),
    )
    return int(middle.x), int(middle.y)


def _leave(rules: _Rules, settings: Settings) -> None:
    """Pick the soldiers of a wave. New mounted archers join those who are still out."""
    attack = settings.get("attack", {})
    skirmish = attack.get("how") == "skirmish"
    rules.rule(
        [
            "up-compare-goal gl-time g:>= gl-late",
            "up-compare-goal gl-ready g:>= gl-smallest",
            "up-compare-goal gl-ready g:< gl-wave-size",
        ],
        ["up-modify-goal gl-wave-size g:= gl-ready"],
    )
    seen = ["goal gl-called 1"] if "follows" in attack else []
    if attack.get("waits"):
        seen = ["up-compare-goal gl-found-others > 0"]
        rules.rule(["true"], ["up-full-reset-search", *_targets(attack), "up-get-search-state gl-found"])
    rules.rule(
        [
            "up-compare-goal gl-time g:>= gl-next-wave",
            *([] if skirmish else ["up-group-size c: wave < 1"]),
            "up-compare-goal gl-ready g:>= gl-wave-size",
            *seen,
        ],
        [
            "up-reset-group c: wave",
            *_found(settings, "g: gl-wave-size"),
            "up-create-group 0 gl-wave-size c: wave",
            "set-goal gl-order 8",
        ],
    )


def _call(rules: _Rules, thing: str, number: int) -> None:
    """Say in each pass whether the person has the thing: a trigger told it, or somebody saw it, and it is not back."""
    kind = rome_id(thing)
    for name, value in {"gl-called": 35, "gl-told": 36, "gl-kept-x": 83, "gl-kept-y": 84}.items():
        rules.constant(name, value)
    at_home = f"set-strategic-number sn-enemy-sighted-response-distance {GUARDS_WITHIN}"
    rules.rule(["true"], ["set-goal gl-told 0", at_home, "disable-self"])
    rules.rule([f"event-detected trigger {number}"], ["set-goal gl-told 1", "disable-self"])
    rules.rule(["true"], ["up-full-reset-search", f"up-find-remote c: {kind} c: 1", "up-get-search-state gl-found"])
    rules.rule(["up-compare-goal gl-found-others > 0"], ["set-goal gl-told 1"])
    rules.rule(["true"], ["up-modify-goal gl-called g:= gl-told", f"up-find-local c: {kind} c: 1"])
    rules.rule(["true"], ["up-get-search-state gl-found"])
    rules.rule(
        ["up-compare-goal gl-found > 0", "up-set-target-object search-local c: 0"],
        ["set-goal gl-called 0", "up-get-point position-object gl-kept-x"],
    )


def _stay(rules: _Rules) -> None:
    """Send a wave to the thing when it is his again, and keep it there."""
    rules.rule(
        ["timer-triggered 2", "goal gl-order 1", "goal gl-called 0"],
        [
            "up-copy-point gl-goal-x gl-kept-x",
            "up-modify-goal gl-wave-ends g:= gl-time",
            "up-modify-goal gl-wave-ends c:+ 900",
        ],
    )


def _reach(rules: _Rules) -> None:
    """Go to the thing itself and fight on the way. Whoever stands beside it gets it, and nobody can attack it."""
    seen = ["timer-triggered 2", "goal gl-order 1", "up-compare-goal gl-found-others > 0"]
    rules.rule(
        [*seen, "up-set-target-object search-remote c: 0"],
        ["up-get-point position-object gl-goal-x", "up-get-point-distance gl-own-x gl-goal-x gl-distance"],
    )
    rules.rule(
        [*seen, "up-compare-goal gl-distance <= 8"],
        ["up-target-point gl-goal-x action-attack-move -1 -1", "set-goal gl-order 0"],
    )


def followed(player: Player, mission: str) -> Object | None:
    """Return the thing that an opponent goes after when the person has it."""
    settings = all_settings().get(mission, {}).get(str(player.number), {})
    name = settings.get("attack", {}).get("follows")
    if name is None:
        return None
    (thing,) = (each for each in player.objects if object_name(each.kind) == name)
    return thing


def has_town(player: Player, mission: str) -> bool:
    """Say whether a script of ours runs a town for an opponent, with villagers who gather."""
    return "town" in all_settings().get(mission, {}).get(str(player.number), {})


def _goal_of(original: Original, thing: Object) -> tuple[int, int]:
    """Give the middle of the place where the person has to bring a thing. He is on his way there."""
    for condition in original.players[0].conditions:
        if condition.kind == "bring to an area" and condition.moved == thing.id:
            x1, y1, x2, y2 = condition.area
            return (x1 + x2) // 2, (y1 + y2) // 2
    raise UnreadableError("Nobody has to bring the thing anywhere, so we do not know where it goes.")


def _targets(attack: _Attack) -> list[str]:
    if "follows" in attack:
        return [f"up-find-remote c: {rome_id(attack['follows'])} c: 5"]
    at = attack.get("at", ["buildings"])
    if unknown := set(at) - TARGETS.keys():
        raise UnreadableError(f"opponents.json names the target `{', '.join(sorted(unknown))}`, and we do not know it.")
    return [f"up-find-remote c: {kind} c: 40" for name in at for kind in TARGETS[name]]


def _aim(rules: _Rules, attack: _Attack) -> None:
    actions = ["up-reset-search 0 0 1 1", "up-filter-distance c: -1 c: -1", *_targets(attack)]
    if attack.get("how") == "skirmish":
        actions += ["up-set-target-point gl-tower-x", f"up-remove-objects search-remote object-data-distance < {TOWER}"]
    if attack.get("avoids"):
        distance = attack.get("avoids", [])[2]
        actions += [
            "up-set-target-point gl-avoid-x",
            f"up-remove-objects search-remote object-data-distance < {distance}",
        ]
    actions += [
        "up-set-target-point gl-own-x",
        "up-clean-search search-remote object-data-distance search-order-asc",
        "up-get-search-state gl-found",
    ]
    rules.rule(["timer-triggered 2", "goal gl-order 1"], actions)


def _waves(original: Original, player: Player, settings: Settings, thing: Object | None) -> Iterator[str]:
    attack = settings.get("attack", {})
    rules = _Rules()
    x, y = _goal_of(original, thing) if thing else _camp(original)
    skirmish = attack.get("how") == "skirmish"
    for name, value in {
        **{"gl-camp-x": 77, "gl-camp-y": 78, "gl-avoid-x": 79, "gl-avoid-y": 80},
        **{"gl-tower-x": 81, "gl-tower-y": 82, "gl-tower-distance": 34},
        **{"wave-grows": attack.get("grows", 1), "seconds-between-orders": 2 if skirmish else 6},
    }.items():
        rules.constant(name, value)
    away = attack.get("avoids", [0, 0, 0])
    places = {"gl-camp-x": x, "gl-camp-y": y, "gl-avoid-x": away[0], "gl-avoid-y": away[1]}
    rules.rule(["true"], [*(f"set-goal {name} {value}" for name, value in places.items()), "disable-self"])
    if thing:
        _call(rules, attack.get("follows", ""), player.number)
    _leave(rules, settings)
    yield "\n".join(rules.lines)
    yield script("general/wave")
    yield script("general/skirmish" if skirmish else "general/fight")
    rules.lines = []
    if attack.get("waits"):  # When nobody is seen any more, the wave goes home.
        rules.rule(["timer-triggered 2", "goal gl-order 1"], ["up-copy-point gl-goal-x gl-home-x"])
    if thing:
        _stay(rules)
    _aim(rules, attack)
    if thing:
        _reach(rules)
    yield "\n".join(rules.lines)
    yield script("general/march")


def _script(original: Original, player: Player, settings: Settings, mission: str) -> str:
    rules = _Rules()
    _by_level(rules, settings)
    parts = [script("general/start"), "\n".join(rules.lines)]
    rules = _Rules()
    if "attack" in settings:
        _ready(rules, player, settings)
    if "town" in settings:
        _saving(rules, settings)
    parts.append("\n".join(rules.lines))
    if "town" in settings:
        rules = _Rules()
        _town(rules, settings["town"])
        parts += [script("general/town"), "\n".join(rules.lines), script("general/flee")]
    rules = _Rules()
    _army(rules, settings)
    parts.append("\n".join(rules.lines))
    if "attack" in settings:
        parts += _waves(original, player, settings, followed(player, mission))
    return in_numbers("\n".join(part.strip("\n") + "\n" for part in parts if part))


def alarm(number: int) -> str:
    """Return the part of a script that tells a trigger when the person hits this player."""
    return script("general/alarm").replace("own-number", str(number))


def script_for(original: Original, mission: str, number: int) -> str:
    """Return the script of an opponent, or the one that stands still when the file does not name him."""
    settings = all_settings().get(mission, {}).get(str(number))
    text = script("still") if settings is None else _script(original, original.players[number - 1], settings, mission)
    return f"{text}\n{alarm(number)}" if number in wakes(mission) else text
