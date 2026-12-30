"""Writes the AI script of an opponent: our general opponent, with the settings of his mission in front.

`settings` says what the numbers are on each level, `waves` leads the attacks, `scouting` a scout, and `signals` what a
script waits for. Whoever is not in opponents.json stands still.
"""

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, replace

from ror_missions import gives_up
from ror_missions.army import count, counted, grow, kinds, train
from ror_missions.army_defaults import with_army
from ror_missions.boat_wood import WAIT, boat_wood, keeps
from ror_missions.bowmen import spared_wait
from ror_missions.conversion import left_out, new_object
from ror_missions.economy import gold_of_a_wave, leaving, settle
from ror_missions.fleet import fleet
from ror_missions.forage import forage
from ror_missions.gatherers import NO_FARM, balance, balances, farmers, feeding, starved, waits_a_while
from ror_missions.guards_home import NO_SOLDIER, AtHome, Post, going_home, home_posts
from ror_missions.home_guard import home_guard
from ror_missions.landing import Landing, by_level, by_sea, reach
from ror_missions.limits import later_forms
from ror_missions.names import object_name
from ror_missions.neighbours import calling
from ror_missions.originals import Original, Player
from ror_missions.our_scripts import Rules, in_numbers, script
from ror_missions.patrols import kept_out, patrol, patrol_start
from ror_missions.placement import clearing
from ror_missions.production import build, razed_by_condition, train_more
from ror_missions.raids import raids
from ror_missions.rally import Door, doors, hears, places, ring, walking
from ror_missions.scouting import search, way
from ror_missions.seeing import peek
from ror_missions.sentries import guards_of, sentries, sentry_names
from ror_missions.settings import (
    RESEARCHES,
    Settings,
    Town,
    Transport,
    all_settings,
    numbers,
    presses,
    rome_id,
)
from ror_missions.shares import FIRST_VILLAGERS, gather
from ror_missions.ship_limit import limited
from ror_missions.shores import (
    APART,
    WARSHIPS,
    beaches,
    boarding,
    camp,
    circle,
    cut_off,
    firing,
    looks,
    moored,
    offshore,
    over_water,
    shore,
    voyage,
)
from ror_missions.signals import MOVED, WAR, signal, watch, wonder
from ror_missions.surplus import RICH
from ror_missions.trickle import gift
from ror_missions.turned import only_his_own
from ror_missions.two_shores import Shore
from ror_missions.waves import SAVES, Leader, leader, ready, waves
from ror_missions.wonder_hold import held
from ror_missions.wonder_sites import sites

# The commands count levels backwards: 4 is the easiest and -1 the hardest of all.
LEVELS = {"standard": "difficulty >= 3", "moderate": "difficulty == 2", "hard": "difficulty <= 1"}
TOWN_FIRST = 6  # So many stand before a town that is left in peace trains a soldier.
GOALS_OF_COUNTS = 50  # The numbers of the goals from 51 on.
LATER = ("Market", "Siege Workshop")  # A transport needs their wood first. Farms wait with them.
WOODEN = WARSHIPS | {"Ballista"}  # They cost wood, which a transport needs first. A Stone Thrower is cargo.


AT_A_TIME = 18


def _by_level(rules: Rules, settings: Settings) -> None:
    values = {level: numbers(level, settings) for level in LEVELS}
    for number, name in enumerate(values["moderate"], start=11):
        rules.constant(name, number)
    for level, fact in LEVELS.items():
        goals = [f"set-goal {name} {value}" for name, value in values[level].items()]
        for start in range(0, len(goals), AT_A_TIME):  # A rule holds 20 facts and actions.
            rules.rule([fact], [*goals[start : start + AT_A_TIME], "disable-self"])


ONE_EACH = "up-compare-goal gl-farms g:< gl-farmers"  # No further Farm before each has its farmer.
SAVES_UNDER = 500  # Food from which on the villagers are trained on Hard, whatever a wave still lacks.


def _saving(rules: Rules, settings: Settings) -> None:
    """Stop the villagers for what cannot wait: what the soldiers need first, and the soldiers of the next wave."""
    enough = f"up-compare-goal gl-villagers >= {FIRST_VILLAGERS}"
    for name in settings.get("researches", [])[:1]:
        rules.rule([enough, f"can-research {RESEARCHES[name]}"], [f"research {RESEARCHES[name]}"])
        waits_a_while(rules, enough, RESEARCHES[name], pressing=presses(settings))
    if "attack" in settings:
        _saves_for_the_wave(rules, settings, enough)


def _saves_for_the_wave(rules: Rules, settings: Settings, enough: str) -> None:
    """Stop the villagers before a wave while its soldiers are missing.

    Attacks that press come so often that the whole pause would be saving. So after the first wave he saves for the
    last third of a pause only, and never while he has fewer than two thirds of the villagers that he wants (#4286).
    Whoever does not press keeps to the rules that he had.
    """
    if presses(settings):
        for name, goal in {"gl-sent": 270, "gl-window": 271, "gl-floor": 272}.items():
            rules.constant(name, goal)
        rules.rule(["true"], ["set-goal gl-sent 0", f"set-goal gl-floor {FIRST_VILLAGERS}", "disable-self"])
        rules.rule(["goal gl-left 1"], ["set-goal gl-sent 1"])
        after = [
            "up-modify-goal gl-window g:= gl-pause",
            "up-modify-goal gl-window c:/ 3",
            f"up-modify-goal gl-window c:min {SAVES}",
            "up-modify-goal gl-saves-from g:= gl-next-wave",
            "up-modify-goal gl-saves-from g:- gl-window",
            "up-modify-goal gl-floor g:= gl-villagers-wanted",
            "up-modify-goal gl-floor c:* 2",
            "up-modify-goal gl-floor c:/ 3",
            f"up-modify-goal gl-floor c:max {FIRST_VILLAGERS}",
        ]
        rules.rule(["goal gl-sent 1"], after)
        enough = "up-compare-goal gl-villagers g:>= gl-floor"
    # On Hard nothing is gained by stopping them while food lies: what a wave then lacks is not food.
    lacking = [f"or (food-amount < {SAVES_UNDER}) (difficulty >= 2)"] if presses(settings) else []
    rules.rule(
        [
            enough,
            *lacking,
            "up-compare-goal gl-time g:> gl-saves-from",
            "up-compare-goal gl-time g:<= gl-next-wave",
            "up-compare-goal gl-ready g:< gl-wave-size",
        ],
        ["set-goal gl-saving 1"],
    )


def _town(rules: Rules, town: Town, waits: list[str]) -> None:
    if town.get("farms_at_once"):  # One at a time: with 2 villagers, two builders left no farmer.
        farm = ["up-compare-goal gl-farms g:< gl-farms-wanted", "up-pending-objects c: farm-first < 1", ONE_EACH]
        rules.rule([*waits, *farm, "can-build farm-first"], ["build farm-first"])
    once = [] if "wonder" in town else ["disable-self"]  # Whoever builds a Wonder goes back to these shares.
    rules.rule(["true"], [*gather(town.get("gather", [100, 0, 0, 0])), *once])
    for name, number in town.get("builds", {}).items():
        kind = rome_id(name)
        first = waits if name in LATER else []
        rules.rule([f"building-type-count-total {kind} < {number}", f"can-build {kind}", *first], [f"build {kind}"])
    for age in town.get("ages", {}):
        when = f"up-compare-goal gl-time g:>= gl-{age.lower().replace(' ', '-')}"
        rules.rule([when, f"can-research {RESEARCHES[age]}"], [f"research {RESEARCHES[age]}"])


def _army(rules: Rules, settings: Settings, number: int) -> None:
    """Train up to a number of each kind. A town that is not attacked has its first villagers before its soldiers."""
    for name in settings.get("researches", []):
        rules.rule([f"can-research {RESEARCHES[name]}"], [f"research {RESEARCHES[name]}"])
    waits = _wood_of_the_landings(settings)
    # A town that never has six villagers waits for those that it can have on the easiest level, by its sheet: the
    # villagers that pay for attacks (economy.py) may never come on a small island.
    sheet = settings.copy()
    _ = sheet.pop("paid", None)
    enough = min(TOWN_FIRST, numbers("standard", sheet)["gl-villagers-wanted"])
    town = settings.get("town", {})
    # Whoever is fed by his buildings trains his soldiers however few villagers are left.
    manned = [] if town.get("trickle") else [f"or (up-compare-goal gl-villagers >= {enough}) (town-under-attack)"]
    ready = [*manned, "or (goal gl-holding 0) (town-under-attack)"] if "town" in settings else []
    spared = _spares_food(rules, settings)
    if presses(settings) and "town" in settings and "monument" not in settings["town"]:  # Its wood is for it.
        _upgrades(rules, settings)
    if "army" in settings:
        count(rules, settings)
        grow(rules, settings, LEVELS, number)
        written = len(rules.lines)
        held = dict.fromkeys(WOODEN, waits)
        newer = {new: old for step in settings["army"] for new, old in step.get("instead", {}).items()}
        for name in (*spared, *(new for new, old in newer.items() if old in spared)):
            held[name] = [*held.get(name, []), *spared.get(newer.get(name, name), [])]
        train(rules, settings, ready, LEVELS, held)
        train_more(rules, settings, list(kinds(settings)), written)
        return
    # All are counted first: a warship can wait for the count of the transport, which stands after it.
    for place, name in enumerate(settings.get("trains", {}), start=1):
        rules.constant(f"gl-count-{place}", GOALS_OF_COUNTS + place)
        rules.rule(["true"], [counted(rome_id(name), place)])
    written = len(rules.lines)
    for place, name in enumerate(settings.get("trains", {}), start=1):
        kind = rome_id(name)
        due = [*ready, f"up-compare-goal gl-count-{place} g:< gl-wanted-{place}", f"can-train {kind}"]
        rules.rule([*due, *(waits if name in WOODEN else []), *spared.get(name, [])], [f"train {kind}"])
    train_more(rules, settings, list(settings.get("trains", {})), written)


def _upgrades(rules: Rules, settings: Settings) -> None:
    """Have a rich town of Hard research what its army would get later. What it heaps up is of no use to it."""
    later = [name for step in settings.get("army", []) for name in step.get("researches", [])]
    for name in later:
        kind = RESEARCHES[name]
        rules.rule([LEVELS["hard"], *RICH, f"can-research {kind}"], [f"research {kind}"])


def _guards(player: Player, buildings: Sequence[Door]) -> tuple[tuple[int, int], ...]:
    """Give where soldiers start who guard a door: near enough to it that the rules of the doors would send them."""
    starts = [(int(t.x), int(t.y)) for t in player.objects if object_name(t.kind) not in NO_SOLDIER]
    return tuple(each for each in starts if any(math.dist(each, door.spot) <= door.wide + 1 for door in buildings))


def _spares_food(rules: Rules, settings: Settings) -> dict[str, list[str]]:
    """Give for each kind of the wave what its training waits for: soldiers beyond the next wave wait for villagers.

    They ate every bit of food (#4286). Not for who lands, whose ships and crews have their own rules, not under attack,
    and not on Easy.
    """
    if not ("attack" in settings and "town" in settings and presses(settings)) or "landing" in settings:
        return {}
    rules.constant("gl-spare-at", 285)
    rules.rule(["true"], ["up-modify-goal gl-spare-at g:= gl-villagers-wanted"])
    for fact in (LEVELS["standard"], "town-under-attack"):
        rules.rule([fact], ["set-goal gl-spare-at 0"])
    rules.rule(
        [LEVELS["hard"], "food-amount >= 500"], ["set-goal gl-spare-at 0"]
    )  # With food to spare nobody has to wait.
    wait = "or (up-compare-goal gl-ready g:< gl-wave-size) (up-compare-goal gl-villagers g:>= gl-spare-at)"
    return {name: [spared_wait(settings, name, wait)] for name in leaving(settings)[0]}


def _gold_share(settings: Settings) -> int:
    """Give the percent of his villagers who dig gold, the least that his town or a step of his army sets."""
    shares = [settings.get("town", {}).get("gather", [100])]
    shares += [step["gather"] for step in settings.get("army", []) if "gather" in step]
    return min((gold for each in shares if (gold := (*each, 0, 0)[2])), default=0)


def _wood_of_a_transport(settings: Settings) -> list[str]:
    """Give what one more building that trains waits for, so that the first transport is built before it."""
    if "wood" not in (landing := settings.get("landing", {})):
        return []
    return [f"or (unit-type-count-total {rome_id('Light Transport')} >= 1) (wood-amount >= {landing['wood']})"]


def _wood_of_the_landings(settings: Settings) -> list[str]:
    """Give what a warship or a Ballista waits for, so that the wood of a landing is not spent on it.

    It is kept while he has no transport.
    """
    landing = settings.get("landing", {})
    if "wood" not in landing:
        return [WAIT] if keeps(settings) else []
    done = f"up-compare-goal gl-count-{list(settings.get('trains', {})).index('Light Transport') + 1} >= 1"
    return [f"or ({done}) (wood-amount >= {landing['wood']})"]


def _until_the_transport(settings: Settings) -> list[str]:
    """Give what a Market, a Siege Workshop and the farms wait for, so that the first transport is built before them."""
    landing = settings.get("landing", {})
    if "wood" not in landing or not landing.get("keeps_yards"):
        return []
    return [f"or (unit-type-count-total {rome_id('Light Transport')} >= 1) (wood-amount >= {landing['wood']})"]


def _town_script(waits: list[str]) -> str:
    """Return the standing rules of a town."""
    text = script("general/town")
    mark = "    ; waits-for-transport\n"
    return text.replace(mark, "".join(f"    ({each})\n" for each in waits)) if waits else text


def _monument(plan: dict[str, int]) -> str:
    """Return the part of a script that begins one Wonder at its place, at once, and keeps its builders on it."""
    rules = Rules()
    for name, value in {"gl-monument-x": 85, "gl-monument-y": 86}.items():
        rules.constant(name, value)
    place = [f"set-goal gl-monument-x {plan['x']}", f"set-goal gl-monument-y {plan['y']}"]
    rules.rule(["true"], [*place, f"up-assign-builders c: 276 c: {plan['builders']}", "disable-self"])
    due = ["up-compare-goal gl-wonders < 1", "goal gl-wonder-state 0"]  # Never a second one.
    rules.rule(
        [*due, "up-pending-objects c: 276 < 1", "can-build 276"],
        ["up-set-target-point gl-monument-x", "up-build place-point 0 c: 276"],
    )
    return in_numbers("\n".join(rules.lines))


@dataclass(frozen=True)
class Shipping:
    """Where a transport lands and a fleet goes. The map tells it, and only who has one of them needs it."""

    landing: Landing | None = None
    water: tuple[int, int] = (0, 0)


def _shipping(original: Original, player: Player, settings: Settings, *, brisk: bool) -> Shipping:
    plan, landing = settings.get("landing"), None
    if plan is not None:
        goal = plan.get("goal")
        first, *others = _beaches(original, player, plan)
        haven = plan.get("harbour")
        harbour = (haven[0], haven[1]) if haven else moored(original, player)
        landing = Landing(
            beach=first,
            spare=others[0] if others else None,
            goal=(goal[0], goal[1]) if goal else camp(original),
            escort=plan.get("escort", False),
            stays_with="as_in_930" not in settings,
            brisk=brisk,
            looks=looks(original, (goal[0], goal[1]) if goal else camp(original)),
            harbour=harbour,
            waits=_waits(player, settings),
            first=0,  # The level sets the times and the size.
            pause=0,
            siege=plan.get("siege", 0),
            near=plan.get("near", 30),
        )
        if start := boarding(player, harbour):
            shores = [first, *others[:1]]
            landing = replace(
                landing,
                inland=circle(original, player, shores, start),
                sails=max(landing.sails, *(voyage(original, player, start, each) for each in shores)),
            )
        shores = [first, *others[:1]]
        escorts = landing.escort
        start = boarding(player, harbour)
        waiting = tuple(offshore(original, player, shores, each, start) for each in shores) if escorts else ()
        coast = firing(original, player, shores, start) if escorts else ()
        landing = replace(landing, off=tuple(cut_off(original, player, first)), waiting=waiting, firing=coast)
        if "other" in plan:
            landing = _with_other(original, player, landing, plan["other"], harbour)
    return Shipping(landing, shore(original, player) if "fleet" in settings else (0, 0))


def _with_other(
    original: Original,
    player: Player,
    landing: Landing,
    plan: dict[str, list[int]],
    harbour: tuple[int, int] | None,
) -> Landing:
    """Add the second land: its beaches, the longer of the voyages, and what is ashore on both."""
    beach, goal, spare = ((plan[name][0], plan[name][1]) for name in ("beach", "goal", "spare"))
    other = Shore(beach, goal, spare, tuple(cut_off(original, player, beach)), looks(original, goal))
    if start := boarding(player, harbour):
        longest = max(voyage(original, player, start, each) for each in (beach, spare))
        landing = replace(
            landing,
            inland=min(landing.inland, circle(original, player, [beach, spare], start)),
            sails=max(landing.sails, longest),
        )
    return replace(landing, other=other)


def _waits(player: Player, settings: Settings) -> tuple[int, ...]:
    """Give what a transport waits for: the move of the person, and with it the war, when his army waits for one."""
    if "moved" not in settings.get("landing", {}):
        return ()
    war = (signal(WAR, player.number),) if settings.get("attack", {}).get("after") == "war" else ()
    return (signal(MOVED, player.number), *war)


def _beaches(original: Original, player: Player, plan: Transport) -> list[tuple[int, int]]:
    """Give where he lands, and the beach for when the person has built there.

    The settings may name the first, and the place that those who are ashore go to. Without a name, both beaches lie
    nearest to that place, or else to the camp of the person.
    """
    named = plan.get("beach")
    first = (named[0], named[1]) if named else None
    found = beaches(original, player, plan.get("goal"), first)  # A named beach also says whose water it is.
    if first is None:
        return found
    return [first, *(each for each in found if max(abs(each[0] - first[0]), abs(each[1] - first[1])) >= APART)]


def _alone(player: Player, landing: Landing, *, wet: bool) -> Landing:
    """Say in a landing whether only a ship brings him to its goal: over the water, where nothing of his stands."""
    far = reach(landing)
    near = any(math.dist((each.x, each.y), landing.goal) <= far for each in player.objects)
    return replace(landing, ships_only=wet and not near)


def _first(settings: Settings, ships: Shipping | None) -> list[str]:
    """Return what stands before the waves: whom he goes for, and the transport."""
    parts: list[str] = []
    if "foe" in settings:
        rules = Rules()
        his = [f"set-strategic-number sn-{each}-player-number {settings.get('foe', 1)}" for each in ("focus", "target")]
        rules.rule(["true"], [*his, "disable-self"])
        parts.append("\n".join(rules.lines))
    if ships and ships.landing:
        parts += [by_sea(ships.landing), by_level()]
    return parts


def _helps(rules: Rules, settings: Settings) -> None:
    """Say how far his soldiers go to help each other."""
    if "helps" in settings:
        far = f"set-strategic-number sn-enemy-sighted-response-distance {settings.get('helps', 0)}"
        rules.rule(["true"], [far, "disable-self"])


def general(
    settings: Settings,
    leads: Leader,
    stops: Sequence[tuple[int, int]] = (),
    ships: Shipping | None = None,
    homes: Sequence[Post] = (),
) -> str:
    """Return the script of our general opponent with these settings. `stops` are the places that a scout looks for."""
    rules = Rules()
    _by_level(rules, settings)
    patrol_start(rules, settings, LEVELS)  # Before every part that leaves the patrol out.
    parts = [script("general/start"), "\n".join(rules.lines)]
    parts += _first(settings, ships)
    rules = Rules()
    sentry_names(rules, settings)
    if "attack" in settings:
        ready(rules, leads, settings)
    sentries(rules, settings)
    patrol(rules, settings)
    if "town" in settings:
        _saving(rules, settings)
        farmers(rules, settings)
        boat_wood(rules, settings)
    if "scouts" in settings:
        search(rules, stops)
    _helps(rules, settings)
    parts.append("\n".join(rules.lines))
    if "town" in settings:
        rules = Rules()
        waits = _until_the_transport(settings)
        _town(rules, settings["town"], waits)
        ages = settings["town"].get("ages", {})
        farms = [
            *waits,
            *(NO_FARM if balances(settings) and presses(settings) else ()),
            *((ONE_EACH,) if settings["town"].get("farms_at_once") else ()),
        ]  # What a further Farm waits for.
        moving = (
            [balance(farms, leads.gold, _gold_share(settings), ages, unused=presses(settings))]
            if balances(settings)
            else []
        )
        moving += [feeding(settings, farms), starved(settings)]
        parts += [_town_script(farms), "\n".join(rules.lines), script("general/flee"), *moving]
        parts.append(build(settings, _wood_of_a_transport(settings)))
    if any(plan in settings.get("town", {}) for plan in ("wonder", "monument")):
        parts.append(watch(leads.number))
    if "wonder" in settings.get("town", {}):
        parts.append(wonder(leads.number, settings.get("sites", []), paid=_paid(settings), follows=_follows(settings)))
    if plan := settings.get("town", {}).get("monument"):
        parts.append(_monument(plan))
    rules = Rules()
    _army(rules, settings, leads.number)
    parts.append("\n".join(rules.lines))
    parts.append(home_guard(settings, [f"up-compare-goal gl-villagers >= {TOWN_FIRST}", "goal gl-holding 0"]))
    if "attack" in settings:
        parts += [*waves(leads, settings), raids(settings, LEVELS), peek(settings)]  # Raids ask what a wave knows.
    if ships and (plan := settings.get("fleet")):
        parts.append(fleet(plan, ships.water))
    beaches = leads.beaches if "landing" in settings else ()
    parts += [
        walking([place for place, _ in leads.gathers], hears(settings), leads.doors),
        going_home(
            homes,
            settings.get("helps", 0),
            beaches,
            AtHome(leads.gathers, leads.doors, leads.guards, bool(guards_of(settings)), leads.slingers),
        ),
    ]
    text = "\n".join(part.strip("\n") + "\n" for part in parts if part)
    text = kept_out(in_numbers(text)) if "patrols" in settings else in_numbers(text)
    text = only_his_own(text, leads.number)
    text = held(text) if _paid(settings) else text
    return "\n".join(part for part in (text, clearing(text)) if part)


def _paid(settings: Settings) -> bool:
    """Say whether he is given what he lacks of the price of his Wonder."""
    return bool(settings.get("town", {}).get("wonder", {}).get("paid"))


def _follows(settings: Settings) -> bool:
    """Say whether his Wonder comes sooner when that of another has fallen."""
    return "after" in settings.get("town", {}).get("wonder", {})


def has_town(player: Player, mission: str) -> bool:
    """Say whether a script of ours runs a town for an opponent, with villagers who gather."""
    return "town" in all_settings().get(mission, {}).get(str(player.number), {})


def outposts(player: Player, settings: Settings) -> dict[str, int]:
    """Count the soldiers on the map who stand too far to ever leave, for an army that grows.

    They count against what he wants of their kind, so he would never replace those who can leave.
    """
    attack = settings.get("attack", {})
    if "army" not in settings or "within" not in attack:
        return {}
    centre = attack.get("around")
    if centre is None:
        (home,) = (thing for thing in player.objects if object_name(thing.kind) == "Town Center")
        centre = [int(home.x), int(home.y)]
    far = [each for each in player.objects if math.dist((each.x, each.y), centre) > attack.get("within", 0)]
    return dict(Counter(name for each in far if (name := object_name(each.kind)) in settings.get("trains", {})))


def _better(player: Player, settings: Settings) -> dict[str, int]:
    """Count the better soldiers that stand at the start, by the older kind against whose number his army counts them.

    Without them in the number, a camp full of them would keep him from training any.
    """
    if not (steps := settings.get("army")):
        return {}
    standing = Counter(new_object(thing.kind) for thing in player.objects if not left_out(thing.kind))
    found = dict[str, int]()
    for name in settings.get("trains", {}):
        forms = later_forms(rome_id(name))
        for new in (new for step in steps for new, old in step.get("instead", {}).items() if old == name):
            forms |= {rome_id(new), *later_forms(rome_id(new))}
        if there := sum(standing[form] for form in forms - {rome_id(name)}):
            found[name] = there
    return found


def script_for(original: Original, mission: str, number: int) -> str:
    """Return the script of an opponent, or the one that stands still when the file does not name him."""
    settings = all_settings().get(mission, {}).get(str(number))
    return script("still") if settings is None else script_of(original, mission, number, settings)


def script_of(original: Original, mission: str, number: int, settings: Settings) -> str:
    """Return the script of an opponent about whom these settings say what he does."""
    player = original.players[number - 1]
    settings = with_army(settle(player, settings), player)
    if razed := razed_by_condition(original, number):
        settings = settings.copy()
        settings["counted"] = razed
    if posts := dict(Counter(outposts(player, settings)) + Counter(_better(player, settings))):
        settings = settings.copy()
        settings["posts"] = posts
    if "wonder" in settings.get("town", {}):
        settings = settings.copy()
        settings["sites"] = sites(original, player)
    stops = way(original, player) if "scouts" in settings else []
    # A mission that is perfect as it was keeps the pace of all its landings, also of who has no such mark (4354).
    perfect = any("as_in_930" in each for each in all_settings().get(mission, {}).values())
    ships = _shipping(original, player, settings, brisk=not perfect)
    leads = replace(leader(original, player, mission), gold=gold_of_a_wave(player, settings))
    if ships.landing:
        spare = (ships.landing.spare,) if ships.landing.spare else ()
        by_land = settings.get("attack", {}).get("how") != "ships"
        cut = tuple(cut_off(original, player)) if by_land else ()
        wet = over_water(original, player, ships.landing.beach)
        if other := ships.landing.other:
            spare += (other.beach,)
        leads = replace(leads, beaches=(ships.landing.beach, *spare), cut=cut, over_water=wet)
        ships = replace(ships, landing=_alone(player, ships.landing, wet=wet))
    # Whoever follows a thing stays with it, and mounted archers come and go by their own rules.
    attack = settings.get("attack", {})
    stays = ("follows" not in attack or "raids" in settings) and attack.get("how") != "skirmish"
    gathers = places(original, player, settings) if stays and "trains" in settings else []
    homes = home_posts(player, gathers, hears(settings)) if stays else []
    leads = replace(
        leads,
        gathers=tuple((each, ring(each, player)) for each in gathers),
        doors=(found := tuple(doors(original, player, settings, gathers))),
        guards=_guards(player, found),
    )
    text = limited(general(settings, leads, stops, ships, homes), settings)
    if foraging := forage(player, settings, original.width):
        text = f"{text}\n{foraging}\n"
    if quits := gives_up.part(original, mission, number, settings, fed=gift(player, mission) is not None):
        text = f"{text}\n{quits}\n"
    if "calls" not in settings:
        return text
    return f"{text}\n{in_numbers(calling(settings['calls'], original, player, LEVELS))}\n"
