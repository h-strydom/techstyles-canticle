"""Writes the part of a script that leads the attacks: who leaves, when, and where a wave goes."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from ror_missions.army import brings_siege
from ror_missions.bowmen import nearest, room_for_one, shooters_first, wanted_at_home, with_bowmen
from ror_missions.conversion import new_object, switched
from ror_missions.cursor import UnreadableError
from ror_missions.cut_off import cut_off_by_water
from ror_missions.following import GUARDS_WITHIN, call, fit_the_group, give_back, join, joins_later, reach, stay
from ror_missions.goals import PERSONS
from ror_missions.mixing import Picking, goals
from ror_missions.mixing import picks as mixed
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.our_scripts import Rules, script
from ror_missions.overdue import a_few_go, no_wait_with_a_wonder
from ror_missions.raids import takes_all
from ror_missions.rally import Door
from ror_missions.roaming import onward, provoked, tour
from ror_missions.sentries import guards_of, spares
from ror_missions.settings import MINUTE, Attack, Settings, all_settings, presses, rome_id
from ror_missions.shores import beside, camp, shore
from ror_missions.sighting import heading, looked, remember
from ror_missions.signals import TOWN, WAR, signal
from ror_missions.surplus import add_the_spare, take_the_spare_off

LONGEST = 20  # Facts and actions of one rule together.
# Seconds that the next wave waits for survivors after its time, by level. A few stay on as a rule: on Hard none.
PATIENCE = 120
SHORTER = {"difficulty == 2": 60, "difficulty <= 1": 0}
TARGETS = {
    "towers": ("tower-class",),
    "walls": ("wall-class", "gate-class"),
    "houses": tuple(str(kind) for kind in (70, 463, 464, 465)),
    "docks": tuple(str(kind) for kind in switched(("Dock",), "buildings")),
    "government": tuple(str(kind) for kind in switched(("Government Center",), "buildings")),
    "villagers": ("villager-class",),
    "farms": ("50",),
    "buildings": ("building-class",),
    "boats": ("trade-boat-class", "fishing-ship-class"),
    "warships": ("warship-class", "transport-ship-class"),
    "soldiers": ("infantry-class", "cavalry-class", "archery-class", "cavalry-archer-class", "slinger-class"),
    "siege": ("siege-weapon-class",),
}
# Who leaves for each kind of attack. Priests and heroes stay at home, and so does a Scout, whose class (947) is not
# here. An attack that takes him names him by his id.
LEAVERS = {
    "skirmish": ("cavalry-archer-class",),
    "ships": ("warship-class",),
    "": ("cavalry-archer-class", "cavalry-class", "infantry-class", "archery-class", "slinger-class"),
}
FIGHTS = {"skirmish": "general/skirmish", "ships": "general/seafight", "": "general/fight"}
CIRCLES_A_RULE = 4  # So many fit into one rule.
TOWER = 10  # Mounted archers want no target so near to a tower, in tiles.
SAVES = 4 * MINUTE  # So long before a wave its soldiers come before more villagers.
WARNS = MINUTE  # So long before his first wave somebody begins the war, because an ally does not fight.
NOBODY = -1  # No unit has this id.
PERSONS_NUMBER = 1  # The player whom a person leads.
ALL_OF_OURS = 240  # As many as a search of our own things can hold. That of others holds 40.


@dataclass(frozen=True)
class Leader:
    """Whose script it is, where his waves go before they have seen anybody, and the hero who stays at home."""

    number: int
    goal: tuple[int, int] = (0, 0)
    hero: int = NOBODY
    beaches: tuple[tuple[int, int], ...] = ()  # Where his transport lands, when he has one.
    cut: tuple[tuple[int, int, int], ...] = ()  # Circles over what his soldiers cannot reach on foot.
    person: tuple[int, int] = (0, 0)  # His camp, for who goes for a rival before that.
    over_water: bool = False  # Whoever his transport sets ashore cannot walk home.
    # Places with room for those who stand at home, each with the tiles within which a man stands at it (rally.py).
    gathers: tuple[tuple[tuple[int, int], int], ...] = ()
    doors: tuple[Door, ...] = ()  # Each building that trains and has a place.
    guards: tuple[tuple[int, int], ...] = ()  # Where soldiers start who guard one of these doors.
    gold: int = 0  # The gold of one of his largest waves, where his attacks press (gatherers.py).
    slingers: bool = False  # He has Slingers, or trains them.


def leader(original: Original, player: Player, mission: str) -> Leader:
    """Read from the map what a script has to know of it.

    Raises:
        UnreadableError: the player has more than one hero, or ships without water.
    """
    heroes = sorted({new_object(thing.kind) for thing in player.objects if object_name(thing.kind) in PERSONS})
    if len(heroes) > 1:
        raise UnreadableError(f"{player.name} has {len(heroes)} heroes, and the script keeps one at home.")
    his = with_bowmen(all_settings().get(mission, {}).get(str(player.number), {}), player)
    attack = his.get("attack", {})
    slings = "Slinger" in {*(object_name(thing.kind) for thing in player.objects), *his.get("trains", {})}
    if things := followed(original, player, mission):
        goal = _goal_of(original, things[0])
    elif place := attack.get("camp"):
        goal = (place[0], place[1])
    elif rival := attack.get("rival"):
        goal = beside(original, player, _seat(original.players[rival - 1]))
    elif attack.get("how") == "ships":
        goal = shore(original, player)
    else:
        goal = beside(original, player, camp(original))
    home = beside(original, player, camp(original)) if "rival" in attack else (0, 0)
    return Leader(player.number, goal, heroes[0] if heroes else NOBODY, person=home, slingers=slings)


def _seat(player: Player) -> tuple[int, int]:
    """Give the place of the Government Center of a rival, which is what he is after."""
    (center,) = (thing for thing in player.objects if object_name(thing.kind) == "Government Center")
    return int(center.x), int(center.y)


def _near(settings: Settings) -> list[str]:
    """Let a search find only who is near enough to home, when the settings ask for that."""
    far = settings.get("attack", {}).get("within")
    centre = _centre(settings.get("attack", {}))
    return [f"up-set-target-point {centre}", f"up-filter-distance c: -1 c: {far}"] if far else []


def _first(settings: Settings, each: str) -> list[str]:
    """Find the siege weapons of a wave, and the Scouts who leave with it."""
    attack = settings.get("attack", {})
    return [
        *(["up-find-local c: siege-weapon-class g: gl-siege"] if attack.get("siege") or brings_siege(settings) else []),
        *([f"up-find-local c: {rome_id('Scout')} {each}"] if attack.get("takes_scouts") else []),
    ]


def _kinds(attack: Attack) -> tuple[str, ...]:
    """Name the kinds that leave, in the order in which they get their places.

    Raises:
        UnreadableError: the settings name a kind that never leaves anyway.
    """
    priests = ("monastery-class",) if "follows" in attack or attack.get("takes_priests") else ()
    kinds = (*LEAVERS[attack.get("how", "")], *priests)
    stays = {f"{name}-class" for name in attack.get("stays", [])}
    leads = f"{attack.get('leads')}-class" if "leads" in attack else kinds[0]
    if unknown := (stays | {leads}) - set(kinds):
        raise UnreadableError(f"opponents.json names the kind `{', '.join(sorted(unknown))}`, which no wave takes.")
    return (leads, *(kind for kind in kinds if kind != leads and kind not in stays))


def _boards(settings: Settings) -> bool:
    """Say whether soldiers on foot can be on their way aboard when a wave is picked."""
    return "landing" in settings and settings.get("attack", {}).get("how") != "ships"


def _held_back(settings: Settings) -> bool:
    """Say whether he waits for his last wave on purpose: it guards a thing, or he fights by turns or for a war."""
    attack = settings.get("attack", {})
    return "follows" in attack or bool(attack.get("turns")) or attack.get("after") == "war"


def _counts_home(settings: Settings) -> bool:
    """Say whether only those at home count for a wave: where the next one does not wait for the last (#4285)."""
    return not _held_back(settings) and settings.get("attack", {}).get("how") != "skirmish"


def _stays(settings: Settings, leads: Leader) -> list[str]:
    """Take out of a search who does not leave."""
    # landing.per: who goes aboard has a flag, and who was set ashore has orders of his own, which a wave would cross.
    flags = ("landing", "landed") if _boards(settings) else ()
    boarding = [f"up-remove-objects search-local object-data-group-flag == {name}" for name in flags]
    if _counts_home(settings):  # Who is still out from the last wave is not at home.
        boarding.append("up-remove-objects search-local object-data-group-flag == wave")
    # Who is on an errand over the water would mislead a wave, which is ordered from the place of its first man.
    if _boards(settings) and leads.over_water:
        boarding.append("up-remove-objects search-local object-data-group-flag == errand")
    boarding += spares(settings)
    return ["up-remove-objects search-local object-data-type == hero", *boarding, *_ashore(settings, leads)]


def _found(settings: Settings, leads: Leader, each: str) -> list[str]:
    """Find our soldiers who may leave."""
    return [
        "up-full-reset-search",
        *_near(settings),
        *_first(settings, each),
        *(f"up-find-local c: {kind} {each}" for kind in _kinds(settings.get("attack", {}))),
        *_stays(settings, leads),
    ]


def _mixes(attack: Attack) -> bool:
    """Say whether a wave shares its places among kinds. Nearest first and everybody need no share."""
    return attack.get("how", "") == "" and not attack.get("nearest") and "follows" not in attack


def _centre(attack: Attack) -> str:
    return "gl-reach-x" if "around" in attack else "gl-home-x"


def _ashore(settings: Settings, leads: Leader) -> list[str]:
    """Leave out whoever a transport has set ashore, because a wave by land could not take him along."""
    if not _boards(settings):
        return []
    return [
        action
        for x, y in leads.beaches
        for action in (
            f"set-goal gl-shore-x {x}",
            f"set-goal gl-shore-y {y}",
            "up-set-target-point gl-shore-x",
            "up-remove-objects search-local object-data-distance g:< gl-ashore",
        )
    ]


def ready(rules: Rules, leads: Leader, settings: Settings) -> None:
    """Count who can leave: all of them but the guards. Mounted archers go alone, and all others are the guards."""
    rules.constant("hero", leads.hero)
    if around := settings.get("attack", {}).get("around"):
        for name, value in {"gl-reach-x": 88, "gl-reach-y": 89}.items():
            rules.constant(name, value)
        place = [f"set-goal gl-reach-x {around[0]}", f"set-goal gl-reach-y {around[1]}"]
        rules.rule(["true"], [*place, "disable-self"])
    if _ashore(settings, leads):
        rules.constant("gl-shore-x", 120)
        rules.constant("gl-shore-y", 121)
    # A guard who is missing is a soldier. Where ships are counted, he takes none of them.
    short = guards_of(settings) and settings.get("attack", {}).get("how") != "ships"
    found = _found(settings, leads, "c: 40")
    counts = [
        "up-get-search-state gl-found",
        "up-modify-goal gl-ready g:= gl-found",
        f"up-modify-goal gl-ready {'g:- gl-watch-lack' if short else 'c:- 0'}",
    ]
    # Too long for one rule on a map with beaches. What the search found stays for the next.
    one = len(found) + len(counts) < LONGEST
    parts = [found[start : start + LONGEST - 1] for start in range(0, len(found), LONGEST - 1)]
    for actions in [[*found, *counts]] if one else [*parts, counts]:
        rules.rule(["true"], actions)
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


# Left out of a group that is made anew, a man keeps its number (tries.md, row 45). So it is taken off first.
ANEW = ("up-modify-group-flag 0 c: wave", "up-reset-group c: wave")


def _free(rules: Rules, *, waits_it_out: bool, pressing: bool, wonder: bool) -> None:
    """Say whether the next wave may leave: the last one is over, or only holds it up.

    Who is left of an old wave gets no order home. The next wave takes off his number and may take him along.
    """
    if not waits_it_out:
        return
    for name, goal in {"gl-free": 494, "gl-held": 495, "gl-patience": 276}.items():
        rules.constant(name, goal)
    if pressing:
        rules.rule(["true"], [f"set-goal gl-patience {PATIENCE}", "disable-self"])
        for fact, seconds in SHORTER.items():
            rules.rule([fact], [f"set-goal gl-patience {seconds}", "disable-self"])
    else:  # A weak or calm town waits a whole pause longer, and no more.
        rules.rule(["true"], [f"up-modify-goal gl-patience {how}" for how in ("g:= gl-pause", f"c:max {PATIENCE}")])
    if wonder:
        no_wait_with_a_wonder(rules)
    held = ["up-modify-goal gl-held g:= gl-time", "up-modify-goal gl-held g:- gl-next-wave"]
    rules.rule(["true"], ["set-goal gl-free 0", *held])
    rules.rule(["up-group-size c: wave < 1"], ["set-goal gl-free 1"])
    # In the pass after a wave has left, `gl-next-wave` is still the old one.
    rules.rule(["up-compare-goal gl-held g:>= gl-patience", "goal gl-left 0"], ["set-goal gl-free 1"])


def _leave(rules: Rules, leads: Leader, settings: Settings) -> None:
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
    if attack.get("after") in {"town", "war"}:
        seen = ["goal gl-begin 1"]
    if attack.get("waits"):
        seen = remember(rules, settings.get("foe", PERSONS_NUMBER), [*_targets(attack), *_away(attack)])
    a_few_go(rules, PATIENCE, seen)
    # A pick that found nobody, or whose men are all dead, is forgotten: no wave was ever picked after it otherwise.
    # It runs before the next pick, when the game has counted the group.
    rules.rule(["goal gl-left 1", "up-group-size c: wave < 1"], ["set-goal gl-left 0"])
    # Survivors hold the next wave only for a time. Mounted archers are joined while they are out.
    holds = not skirmish and _held_back(settings)
    _free(
        rules,
        waits_it_out=not skirmish and not holds,
        pressing=presses(settings),
        wonder="wonder" in settings.get("town", {}),
    )
    when = [
        *cut_off_by_water(rules, leads.number, settings),
        "up-compare-goal gl-time g:>= gl-next-wave",
        # Mounted archers are joined while they are out, but never before the game has counted who just left.
        "goal gl-left 0" if skirmish else "up-group-size c: wave < 1" if holds else "goal gl-free 1",
        "up-compare-goal gl-ready g:>= gl-wave-size",
        *([] if skirmish else ["goal gl-left 0"]),  # A wave that has just left is not picked again.
        # In the pass in which the passengers are picked, their group and its flag do not count yet.
        *(["up-compare-goal gl-landing-step != 2"] if _boards(settings) else []),
        *seen,
        *wanted_at_home(rules, settings, _stays(settings, leads), "gl-wave-size"),
    ]
    add_the_spare(rules, settings)
    join(rules, _finds(settings) if _counts_home(settings) else [])  # In front of the pick: a pass of its own.
    fit_the_group(rules, _finds(settings) if _counts_home(settings) else [])
    if _mixes(attack):
        kinds = shooters_first(_kinds(attack))
        for name, value in goals(kinds).items():
            rules.constant(name, value)
        first = [*_first(settings, f"c: {ALL_OF_OURS}"), *room_for_one(settings, _stays(settings, leads))]
        picking = Picking(_near(settings), first, _stays(settings, leads), kinds)
        picks, anew = _anew(settings, mixed(picking))
    else:
        picks, anew = _anew(settings, _found(settings, leads, f"c: {ALL_OF_OURS}"))
        picks += nearest(settings, _stays(settings, leads)) if attack.get("nearest") else []
    # All of them are found, and cut to the size last. A search for so many found those whom a ship had set ashore,
    # they were left out again, and nobody left on foot.
    picks.append("up-remove-objects search-local object-data-index g:>= gl-wave-size")
    # Too long for one rule. What a search found stays for the next.
    if _ashore(settings, leads) or len(when) + len(picks) + len(anew) + 2 > LONGEST:
        room = LONGEST - len(when)
        start = 0
        while start < len(picks):
            end = start + room
            end -= end < len(picks) and picks[end - 1].startswith("up-set-target-point")  # Not without its question.
            rules.rule(when, picks[start:end])
            start = end
        picks = []
    joining = joins_later(_finds(settings) if _counts_home(settings) else [])
    rules.rule(when, [*picks, *anew, "up-create-group 0 0 c: wave", "set-goal gl-left 2", *joining])
    if attack.get("siege_waits"):
        rules.rule(["goal gl-left 1", "up-group-size c: wave > 0"], ["up-modify-goal gl-siege g:= gl-siege-later"])
    first, largest = attack.get("size", [1, 1])
    if first > largest:
        later = attack.get("smallest", 1)
        rules.rule(["goal gl-left 1", "up-group-size c: wave > 0"], [f"set-goal gl-smallest {later}"])
    give_back(rules, _finds(settings) if _counts_home(settings) else [])
    take_the_spare_off(rules, settings)
    # The few did not make his waves small for good.
    left = ["goal gl-left 1", "up-group-size c: wave > 0", "up-compare-goal gl-short > 0"]
    rules.rule(left, ["up-modify-goal gl-wave-size g:= gl-short", "set-goal gl-short 0"])


def _finds(settings: Settings) -> list[str]:
    """Search for every kind of soldier that can be out with a wave."""
    kinds = dict.fromkeys(("siege-weapon-class", *_kinds(settings.get("attack", {}))))
    scouts = [f"up-find-local c: {rome_id('Scout')} c: 240"] if settings.get("attack", {}).get("takes_scouts") else []
    return [*(f"up-find-local c: {kind} c: 240" for kind in kinds), *scouts]


def _anew(settings: Settings, search: Sequence[str]) -> tuple[list[str], list[str]]:
    """Give the search for a wave, and what stands before the group of it. The group is made anew.

    Where only those at home count, those still out keep their mark and join the new group (following.py).
    """
    return (list(search), []) if _counts_home(settings) else ([*ANEW, *search], [])


def _wait(rules: Rules, leads: Leader, attack: Attack) -> None:
    """Hear from a trigger that the person has a town."""
    if attack.get("after") == "town":
        rules.constant("gl-begin", 41)
        rules.rule(["true"], ["set-goal gl-begin 0", "disable-self"])
        rules.rule([f"event-detected trigger {signal(TOWN, leads.number)}"], ["set-goal gl-begin 1", "disable-self"])


def _rival(rules: Rules, leads: Leader, rival: int, *, finds: bool) -> None:
    """Go for the rival until a building of the person has been seen, or until the minute of `finds`."""
    rules.constant("gl-found-you", 40)
    rules.rule(["true"], ["set-goal gl-found-you 0", "disable-self"])
    x, y = leads.person
    found = ["set-goal gl-found-you 1", f"set-goal gl-camp-x {x}", f"set-goal gl-camp-y {y}"]
    if finds:
        his = "set-strategic-number sn-focus-player-number 1"
        rules.rule(["goal gl-found-you 0", "up-compare-goal gl-time g:>= gl-finds-at"], [*found, his])
    rules.rule(
        ["goal gl-found-you 0"],
        [
            "set-strategic-number sn-focus-player-number 1",
            "up-full-reset-search",
            "up-find-remote c: building-class c: 1",
            "up-get-search-state gl-found",
        ],
    )
    rules.rule(["goal gl-found-you 0", "up-compare-goal gl-found-others > 0"], found)
    rules.rule(["goal gl-found-you 0"], [f"set-strategic-number sn-focus-player-number {rival}"])


def _turns(rules: Rules, leads: Leader, rival: int) -> None:
    """Send every third wave to the rival again, once he has found the person. A goal counts each wave once."""
    rules.constant("gl-turn", 166)
    rules.constant("gl-turned", 167)
    rules.rule(["true"], ["set-goal gl-turn 0", "set-goal gl-turned 0", "disable-self"])
    fresh = ["goal gl-left 1", "goal gl-turned 0", "goal gl-found-you 1"]
    rules.rule(fresh, ["up-modify-goal gl-turn c:+ 1"])
    for number, (x, y), when in (
        (PERSONS_NUMBER, leads.person, "up-compare-goal gl-turn < 3"),
        (rival, leads.goal, "up-compare-goal gl-turn >= 3"),
    ):
        actions = [
            f"set-strategic-number sn-focus-player-number {number}",
            f"set-goal gl-camp-x {x}",
            f"set-goal gl-camp-y {y}",
            *(["set-goal gl-turn 0"] if number == rival else []),
        ]
        rules.rule([*fresh, when], actions)
    rules.rule(["goal gl-left 1"], ["set-goal gl-turned 1"])
    rules.rule(["up-compare-goal gl-left != 1"], ["set-goal gl-turned 0"])


def _war(rules: Rules, leads: Leader, attack: Attack) -> None:
    """Hear from a trigger that the person has begun the war."""
    waits, latest = attack.get("after") == "war", "war_latest" in attack
    if not waits and not latest:
        return
    war = f"event-detected trigger {signal(WAR, leads.number)}"
    if waits:
        rules.constant("gl-begin", 41)
        rules.rule(["true"], ["set-goal gl-begin 0", "disable-self"])
        later = [
            "up-modify-goal gl-next-wave g:= gl-time",
            "up-modify-goal gl-next-wave g:+ gl-first",
            "up-modify-goal gl-saves-from g:= gl-next-wave",
            f"up-modify-goal gl-saves-from c:- {SAVES}",
            "up-modify-goal gl-late g:= gl-next-wave",
            "up-modify-goal gl-late g:+ gl-pause",
        ]
        rules.rule([war], ["set-goal gl-begin 1", *later, "disable-self"])
        return
    rules.constant("gl-soon", 42)
    sooner = ["up-modify-goal gl-soon g:= gl-time", "up-modify-goal gl-soon g:+ gl-war-latest"]
    rules.rule([war], [*sooner, "up-modify-goal gl-next-wave g:min gl-soon", "disable-self"])


def _away(attack: Attack) -> list[str]:
    """Drop every target that lies near the place which he avoids."""
    if not attack.get("avoids"):
        return []
    distance = attack.get("avoids", [])[2]
    return ["up-set-target-point gl-avoid-x", f"up-remove-objects search-remote object-data-distance < {distance}"]


def followed(original: Original, player: Player, mission: str) -> list[Object]:
    """Return the things that an opponent goes after when the person has one.

    They are his own. When he has none, he guards the one of nobody that lies nearest to where his first man stands, or
    with `follows_all` every one of them.
    """
    settings = all_settings().get(mission, {}).get(str(player.number), {})
    name = settings.get("attack", {}).get("follows")
    if name is None:
        return []
    if his := [each for each in player.objects if object_name(each.kind) == name]:
        return his
    there = [each for each in original.neutral if object_name(each.kind) == name]
    if settings.get("attack", {}).get("follows_all"):
        return there
    first = player.objects[0]
    return [min(there, key=lambda each: (each.x - first.x) ** 2 + (each.y - first.y) ** 2)]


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
    return targets(attack.get("at", ["buildings"]))


def targets(at: list[str]) -> list[str]:
    """Return the searches for the targets of these names."""
    if unknown := set(at) - TARGETS.keys():
        raise UnreadableError(f"opponents.json names the target `{', '.join(sorted(unknown))}`, and we do not know it.")
    return [f"up-find-remote c: {kind} c: 40" for name in at for kind in TARGETS[name]]


def _aim(rules: Rules, leads: Leader, attack: Attack) -> None:
    actions = ["up-reset-search 0 0 1 1", "up-filter-distance c: -1 c: -1", *_targets(attack)]
    if attack.get("how") == "skirmish":
        actions += ["up-set-target-point gl-tower-x", f"up-remove-objects search-remote object-data-distance < {TOWER}"]
    actions += _away(attack)
    when = ["timer-triggered 2", "goal gl-order 1"]
    if leads.cut and attack.get("how") != "ships":
        rules.rule(when, actions)
        for place in range(0, len(leads.cut), CIRCLES_A_RULE):
            rules.rule(when, across(leads.cut[place : place + CIRCLES_A_RULE]))
        actions = []
    actions += [
        "up-set-target-point gl-own-x",
        "up-clean-search search-remote object-data-distance search-order-asc",
        "up-get-search-state gl-found",
    ]
    rules.rule(when, actions)


def across(circles: tuple[tuple[int, int, int], ...], at: str = "gl-off") -> list[str]:
    """Drop the targets that lie across the water."""
    return [
        action
        for x, y, far in circles
        for action in (
            f"set-goal {at}-x {x}",
            f"set-goal {at}-y {y}",
            f"up-set-target-point {at}-x",
            f"up-remove-objects search-remote object-data-distance < {far}",
        )
    ]


def march(attack: Attack, *, siege: bool) -> str:
    """Give the orders of a wave on the way. Only one by land with siege weapons has a part for them."""
    part = script("general/siege-walls") + "\n" if siege and not attack.get("how") else ""
    # Who follows a thing stands at it on purpose, and ships and archers on horses have orders of their own.
    stuck = script("general/stuck") + "\n" if not attack.get("how") and "follows" not in attack else ""
    return script("general/march").replace("; siege-at-walls\n", part).replace("; stuck\n", stuck)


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
        **{"wave-grows": attack.get("grows", 1), "seconds-between-orders": 2 if skirmish else 6, "stuck-passes": 10},
    }.items():
        rules.constant(name, value)
    if leads.cut:
        rules.constant("gl-off-x", 125)
        rules.constant("gl-off-y", 126)
    away = attack.get("avoids", [0, 0, 0])
    places = {"gl-camp-x": x, "gl-camp-y": y, "gl-avoid-x": away[0], "gl-avoid-y": away[1], "gl-tower-distance": 99}
    rules.rule(["true"], [*(f"set-goal {name} {value}" for name, value in places.items()), "disable-self"])
    if follows:
        call(rules, attack.get("follows", ""), leads.number)
    _wait(rules, leads, attack)
    provoked(rules, attack, leads.goal)
    _war(rules, leads, attack)
    if rival := attack.get("rival"):
        _rival(rules, leads, rival, finds="finds" in attack)
    takes_all(rules, settings)
    _leave(rules, leads, settings)
    if rival := attack.get("rival"):
        _turns(rules, leads, rival)
    tour(rules, attack)
    yield "\n".join(rules.lines)
    yield script("general/wave")
    yield script(FIGHTS[how])
    rules.lines = []
    if attack.get("waits"):
        heading(rules)
    if follows:
        stay(rules)
    _aim(rules, leads, attack)
    if attack.get("waits"):
        looked(rules)
    onward(rules, attack)
    if follows:
        reach(rules)
    yield "\n".join(rules.lines)
    yield march(attack, siege=bool(attack.get("siege")) or brings_siege(settings))
