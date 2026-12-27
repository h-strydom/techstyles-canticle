"""Writes the part of a script that leads the attacks: who leaves, when, and where a wave goes."""

from collections.abc import Iterator
from dataclasses import dataclass

from ror_missions.conversion import new_object, switched
from ror_missions.cursor import UnreadableError
from ror_missions.goals import PERSONS
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.our_scripts import Rules, script
from ror_missions.settings import MINUTE, Attack, Settings, all_settings, rome_id
from ror_missions.shores import camp, shore
from ror_missions.signals import TOWN, WAR, signal

TARGETS = {
    "towers": ("tower-class",),
    "walls": ("wall-class", "gate-class"),
    "houses": tuple(str(kind) for kind in (70, 463, 464, 465)),
    "docks": tuple(str(kind) for kind in switched(("Dock",), "buildings")),
    "villagers": ("villager-class",),
    "farms": ("50",),
    "buildings": ("building-class",),
    "boats": ("trade-boat-class", "fishing-ship-class"),
    "warships": ("warship-class", "transport-ship-class"),
}
# Who leaves for each kind of attack. Priests and heroes stay at home, and so does a Scout, whose class (947) is not
# here. An attack that takes him names him by his id.
LEAVERS = {
    "skirmish": ("cavalry-archer-class",),
    "ships": ("warship-class",),
    "": ("cavalry-archer-class", "cavalry-class", "infantry-class", "archery-class", "slinger-class"),
}
FIGHTS = {"skirmish": "general/skirmish", "ships": "general/seafight", "": "general/fight"}
TOWER = 10  # Mounted archers want no target so near to a tower, in tiles.
SAVES = 4 * MINUTE  # So long before a wave its soldiers come before more villagers.
GUARDS_WITHIN = 12  # So far those go who guard a thing or a place, in tiles. All others go 25.
WARNS = MINUTE  # So long before his first wave somebody begins the war, because an ally does not fight.
NOBODY = -1  # No unit has this id.
ALL_OF_OURS = 240  # As many as a search of our own things can hold. That of others holds 40.


@dataclass(frozen=True)
class Leader:
    """Whose script it is, where his waves go before they have seen anybody, and the hero who stays at home."""

    number: int
    goal: tuple[int, int] = (0, 0)
    hero: int = NOBODY
    person: tuple[int, int] = (0, 0)  # His camp, for who goes for a rival before that.


def leader(original: Original, player: Player, mission: str) -> Leader:
    """Read from the map what a script has to know of it.

    Raises:
        UnreadableError: the player has more than one hero, or ships without water.
    """
    heroes = sorted({new_object(thing.kind) for thing in player.objects if object_name(thing.kind) in PERSONS})
    if len(heroes) > 1:
        raise UnreadableError(f"{player.name} has {len(heroes)} heroes, and the script keeps one at home.")
    attack = all_settings().get(mission, {}).get(str(player.number), {}).get("attack", {})
    if thing := followed(player, mission):
        goal = _goal_of(original, thing)
    elif attack.get("how") == "ships":
        goal = shore(original, player)
    else:
        goal = camp(original)
    if rival := attack.get("rival"):
        goal = _seat(original.players[rival - 1])
    if place := attack.get("camp"):
        goal = (place[0], place[1])
    home = camp(original) if "rival" in attack else (0, 0)
    return Leader(player.number, goal, heroes[0] if heroes else NOBODY, home)


def _seat(player: Player) -> tuple[int, int]:
    """Give the place of the Government Center of a rival, which is what he is after."""
    (center,) = (thing for thing in player.objects if object_name(thing.kind) == "Government Center")
    return int(center.x), int(center.y)


def _found(settings: Settings, each: str) -> list[str]:
    """Find our soldiers who may leave."""
    attack = settings.get("attack", {})
    scouts = (str(rome_id("Scout")),) if attack.get("takes_scouts") else ()
    kinds = (*scouts, *LEAVERS[attack.get("how", "")], *(("monastery-class",) if "follows" in attack else ()))
    return [
        "up-full-reset-search",
        *(
            ["up-set-target-point gl-home-x", f"up-filter-distance c: -1 c: {far}"]
            if (far := attack.get("within"))
            else []
        ),
        *(["up-find-local c: siege-weapon-class g: gl-siege"] if attack.get("siege") else []),
        *(f"up-find-local c: {kind} {each}" for kind in kinds),
        "up-remove-objects search-local object-data-type == hero",
    ]


def ready(rules: Rules, leads: Leader, settings: Settings) -> None:
    """Count who can leave: all of them but the guards. Mounted archers go alone, and all others are the guards."""
    rules.constant("hero", leads.hero)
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
    if settings.get("attack", {}).get("within"):
        rules.rule(
            ["true"], [f"set-strategic-number sn-enemy-sighted-response-distance {GUARDS_WITHIN}", "disable-self"]
        )
    if settings.get("attack", {}).get("turns"):
        rules.constant("gl-war", 37)
        rules.rule(
            ["true"], ["up-modify-goal gl-war g:= gl-first", f"up-modify-goal gl-war c:- {WARNS}", "disable-self"]
        )
        rules.rule(["up-compare-goal gl-time g:>= gl-war"], [f"set-signal {leads.number}", "disable-self"])


def _leave(rules: Rules, settings: Settings) -> None:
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
    if "after" in attack:
        seen = ["goal gl-begin 1"]
    if attack.get("waits"):
        seen = ["up-compare-goal gl-found-others > 0"]
        sought = [*_targets(attack), *_left_out(attack)]
        rules.rule(["true"], ["up-full-reset-search", *sought, "up-get-search-state gl-found"])
    rules.rule(
        [
            "up-compare-goal gl-time g:>= gl-next-wave",
            *([] if skirmish else ["up-group-size c: wave < 1"]),
            "up-compare-goal gl-ready g:>= gl-wave-size",
            *seen,
        ],
        [
            "up-reset-group c: wave",
            # Whoever sorts by distance needs all of them first: the group takes its size from the front.
            *_found(settings, f"c: {ALL_OF_OURS}" if attack.get("nearest") else "g: gl-wave-size"),
            *(_nearest() if attack.get("nearest") else []),
            "up-create-group 0 gl-wave-size c: wave",
            "set-goal gl-order 8",
        ],
    )
    if attack.get("siege_waits"):
        rules.rule(["goal gl-order 8", "up-group-size c: wave > 0"], ["up-modify-goal gl-siege g:= gl-siege-later"])


def _nearest() -> list[str]:
    return ["up-set-target-point gl-camp-x", "up-clean-search search-local object-data-distance search-order-asc"]


def _wait(rules: Rules, leads: Leader, attack: Attack) -> None:
    """Hear from a trigger that the person has a town."""
    if attack.get("after") == "town":
        rules.constant("gl-begin", 41)
        rules.rule(["true"], ["set-goal gl-begin 0", "disable-self"])
        rules.rule([f"event-detected trigger {signal(TOWN, leads.number)}"], ["set-goal gl-begin 1", "disable-self"])
    if attack.get("after") == "war":
        rules.constant("gl-begin", 41)
        rules.rule(["true"], ["set-goal gl-begin 0", "disable-self"])
        rules.rule(
            [f"event-detected trigger {signal(WAR, leads.number)}"],
            [
                "set-goal gl-begin 1",
                "up-modify-goal gl-next-wave g:= gl-time",
                "up-modify-goal gl-next-wave g:+ gl-first",
                "up-modify-goal gl-saves-from g:= gl-next-wave",
                f"up-modify-goal gl-saves-from c:- {SAVES}",
                "up-modify-goal gl-late g:= gl-next-wave",
                "up-modify-goal gl-late g:+ gl-pause",
                "disable-self",
            ],
        )


def _rival(rules: Rules, leads: Leader, rival: int) -> None:
    """Go for the rival until a building of the person has been seen."""
    rules.constant("gl-found-you", 39)
    rules.rule(["true"], ["set-goal gl-found-you 0", "disable-self"])
    rules.rule(
        ["goal gl-found-you 0"],
        [
            "set-strategic-number sn-focus-player-number 1",
            "up-full-reset-search",
            "up-find-remote c: building-class c: 1",
            "up-get-search-state gl-found",
        ],
    )
    x, y = leads.person
    rules.rule(
        ["goal gl-found-you 0", "up-compare-goal gl-found-others > 0"],
        ["set-goal gl-found-you 1", f"set-goal gl-camp-x {x}", f"set-goal gl-camp-y {y}"],
    )
    rules.rule(["goal gl-found-you 0"], [f"set-strategic-number sn-focus-player-number {rival}"])


def _call(rules: Rules, thing: str, number: int) -> None:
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


def _stay(rules: Rules) -> None:
    """Send a wave to the thing when it is his again, and keep it there."""
    rules.rule(
        ["timer-triggered 2", "goal gl-order 1", "goal gl-called 0"],
        [
            "up-copy-point gl-goal-x gl-kept-x",
            "up-modify-goal gl-wave-ends g:= gl-time",
            "up-modify-goal gl-wave-ends c:+ 900",
        ],
    )


def _reach(rules: Rules) -> None:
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


def _goal_of(original: Original, thing: Object) -> tuple[int, int]:
    """Give the middle of the place where the person has to bring a thing. He is on his way there."""
    for condition in original.players[0].conditions:
        if condition.kind == "bring to an area" and condition.moved == thing.id:
            x1, y1, x2, y2 = condition.area
            return (x1 + x2) // 2, (y1 + y2) // 2
    raise UnreadableError("Nobody has to bring the thing anywhere, so we do not know where it goes.")


def _targets(attack: Attack) -> list[str]:
    if "follows" in attack:
        return [f"up-find-remote c: {rome_id(attack['follows'])} c: 5"]
    at = attack.get("at", ["buildings"])
    if unknown := set(at) - TARGETS.keys():
        raise UnreadableError(f"opponents.json names the target `{', '.join(sorted(unknown))}`, and we do not know it.")
    return [f"up-find-remote c: {kind} c: 40" for name in at for kind in TARGETS[name]]


def _left_out(attack: Attack) -> list[str]:
    """Take out what was found at a place that he keeps away from."""
    if not attack.get("avoids"):
        return []
    distance = attack.get("avoids", [])[2]
    return ["up-set-target-point gl-avoid-x", f"up-remove-objects search-remote object-data-distance < {distance}"]


def _aim(rules: Rules, attack: Attack) -> None:
    actions = ["up-reset-search 0 0 1 1", "up-filter-distance c: -1 c: -1", *_targets(attack)]
    if attack.get("how") == "skirmish":
        actions += ["up-set-target-point gl-tower-x", f"up-remove-objects search-remote object-data-distance < {TOWER}"]
    actions += [
        *_left_out(attack),
        "up-set-target-point gl-own-x",
        "up-clean-search search-remote object-data-distance search-order-asc",
        "up-get-search-state gl-found",
    ]
    rules.rule(["timer-triggered 2", "goal gl-order 1"], actions)


def waves(leads: Leader, settings: Settings) -> Iterator[str]:
    """Give the parts of a script that send the waves, one after the other."""
    attack = settings.get("attack", {})
    rules = Rules()
    how = attack.get("how", "")
    x, y = leads.goal
    skirmish, follows = how == "skirmish", "follows" in attack
    for name, value in {
        **{"gl-camp-x": 77, "gl-camp-y": 78, "gl-avoid-x": 79, "gl-avoid-y": 80},
        **{"gl-tower-x": 81, "gl-tower-y": 82, "gl-tower-distance": 34},
        **{"wave-grows": attack.get("grows", 1), "seconds-between-orders": 2 if skirmish else 6},
    }.items():
        rules.constant(name, value)
    away = attack.get("avoids", [0, 0, 0])
    places = {"gl-camp-x": x, "gl-camp-y": y, "gl-avoid-x": away[0], "gl-avoid-y": away[1]}
    rules.rule(["true"], [*(f"set-goal {name} {value}" for name, value in places.items()), "disable-self"])
    if follows:
        _call(rules, attack.get("follows", ""), leads.number)
    _wait(rules, leads, attack)
    if rival := attack.get("rival"):
        _rival(rules, leads, rival)
    _leave(rules, settings)
    yield "\n".join(rules.lines)
    yield script("general/wave")
    yield script(FIGHTS[how])
    rules.lines = []
    if attack.get("waits"):  # When nobody is seen any more, the wave goes home.
        rules.rule(["timer-triggered 2", "goal gl-order 1"], ["up-copy-point gl-goal-x gl-home-x"])
    if follows:
        _stay(rules)
    _aim(rules, attack)
    if follows:
        _reach(rules)
    yield "\n".join(rules.lines)
    yield script("general/march")
