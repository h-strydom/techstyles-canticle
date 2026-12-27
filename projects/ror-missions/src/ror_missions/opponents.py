"""Writes the AI script of an opponent: our general opponent, with the settings of his mission in front.

`settings` says what the numbers are on each level, `waves` leads the attacks, `scouting` a scout, and `signals` what a
script waits for. Whoever is not in opponents.json stands still.
"""

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, replace

from ror_missions.army import count, grow, train
from ror_missions.fleet import fleet
from ror_missions.landing import Landing, by_level, by_sea
from ror_missions.limits import later_forms
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.our_scripts import Rules, in_numbers, script
from ror_missions.scouting import search, way
from ror_missions.settings import SAVING_STEPS, Settings, Town, Transport, all_settings, numbers, rome_id
from ror_missions.shores import APART, WARSHIPS, beaches, boarding, camp, circle, cut_off, shore, voyage
from ror_missions.signals import MOVED, WAR, signal, trickle_signal, wonder
from ror_missions.sources import HARD
from ror_missions.trickle import gets_resources
from ror_missions.waves import Leader, leader, ready, waves

# The commands count levels backwards: 4 is the easiest and -1 the hardest of all.
LEVELS = {"standard": "difficulty >= 3", "moderate": "difficulty == 2", "hard": "difficulty <= 1"}
# These have names of their own, because the originals do not hold them on every map.
RESEARCHES = {
    **{"Battle Axe": 63, "Wheel": 28, "Woodworking": 107, "Domestication": 81, "Gold Mining": 108, "Toolworking": 46},
    **{"Tool Age": 101, "Bronze Age": 102, "Iron Age": 103, "Leather Armor for Infantry": 40, "Improved Bow": 56},
    **{"Elephant Archers": 61, "War Elephants": 70, "Cavalry": 69, "Broad Sword": 65, "Long Sword": 66},
    **{"Leather Armor for Archers": 41, "Scale Armor for Infantry": 43, "Scale Armor for Archers": 44},
    **{"Metalworking": 51, "Bronze Shield": 47},
    **{"Chariot Archer": 59, "Horse Archer": 60, "Chariot": 68, "Ballista": 58, "War Galley": 5, "Composite Bow": 57},
}
FIRST_VILLAGERS = 7  # So many come before everything else.
TOWN_FIRST = 6  # So many stand before a town that is left in peace trains a soldier.
GOALS_OF_COUNTS = 50  # The numbers of the goals from 51 on.
FORM = 96  # The goal for the count of one later form.
RESOURCES = ("food", "wood", "gold", "stone")


def _by_level(rules: Rules, settings: Settings) -> None:
    values = {level: numbers(level, settings) for level in LEVELS}
    for number, name in enumerate(values["moderate"], start=11):
        rules.constant(name, number)
    for level, fact in LEVELS.items():
        rules.rule([fact], [*(f"set-goal {name} {value}" for name, value in values[level].items()), "disable-self"])


def _saving(rules: Rules, settings: Settings) -> None:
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


def _keep_food(rules: Rules, town: Town) -> None:
    """Keep the food for a goal of the mission: an eighth of it from the first minute on, and all of it at the end.

    What comes in above that he may spend, so his attacks go on. Whoever has lost most villagers replaces them first.
    He may not be done before the last minute either. So when only an eighth is missing, his villagers cut wood.
    """
    if "keeps_food" not in town:
        return
    amount = round(town["keeps_food"][0])
    rules.constant("gl-keeps-mark", 38)
    rules.rule(["true"], ["up-modify-goal gl-keeps-mark g:= gl-keeps-from"])
    for step in range(1, SAVING_STEPS + 1):
        rules.rule(
            [
                f"up-compare-goal gl-villagers >= {FIRST_VILLAGERS}",
                "up-compare-goal gl-time g:>= gl-keeps-mark",
                f"food-amount < {amount * step // SAVING_STEPS}",
            ],
            ["set-goal gl-saving 1", "set-goal gl-holding 1"],
        )
        rules.rule(["true"], ["up-modify-goal gl-keeps-mark g:+ gl-keeps-step"])
    nearly = amount * (SAVING_STEPS - 1) // SAVING_STEPS
    rules.rule(["true"], _gather(town.get("gather", [100, 0, 0, 0])))
    rules.rule(["up-compare-goal gl-time g:< gl-keeps-end", f"food-amount >= {nearly}"], _gather([0, 100, 0, 0]))


def _gather(shares: list[int]) -> list[str]:
    return [
        f"set-strategic-number sn-{name}-gatherer-percentage {part}"
        for name, part in zip(RESOURCES, shares, strict=True)
    ]


def _town(rules: Rules, town: Town) -> None:
    if "keeps_food" not in town:
        once = [] if "wonder" in town else ["disable-self"]  # Whoever builds a Wonder goes back to these shares.
        rules.rule(["true"], [*_gather(town.get("gather", [100, 0, 0, 0])), *once])
    for name, number in town.get("builds", {}).items():
        kind = rome_id(name)
        rules.rule([f"building-type-count-total {kind} < {number}", f"can-build {kind}"], [f"build {kind}"])
    for age in town.get("ages", {}):
        when = f"up-compare-goal gl-time g:>= gl-{age.lower().replace(' ', '-')}"
        rules.rule([when, f"can-research {RESEARCHES[age]}"], [f"research {RESEARCHES[age]}"])


def _army(rules: Rules, settings: Settings, number: int) -> None:
    """Train up to a number of each kind. A town that is not attacked has its first villagers before its soldiers."""
    for name in settings.get("researches", []):
        rules.rule([f"can-research {RESEARCHES[name]}"], [f"research {RESEARCHES[name]}"])
    waits = _wood_of_the_landings(settings)
    # A town that never has six villagers waits for those that it can have on the easiest level.
    enough = min(TOWN_FIRST, numbers("standard", settings)["gl-villagers-wanted"])
    ready = (
        [
            f"or (up-compare-goal gl-villagers >= {enough}) (town-under-attack)",
            # Whoever saves for a goal still pays for the soldiers of his next attack, and saves what is beyond.
            "or (goal gl-holding 0) (up-compare-goal gl-ready g:< gl-wave-size)"
            if "keeps_food" in settings["town"]
            else "or (goal gl-holding 0) (town-under-attack)",
        ]
        if "town" in settings
        else []
    )
    if "army" in settings:
        count(rules, settings)
        grow(rules, settings, LEVELS, number)
        train(rules, settings, ready, LEVELS)
        return
    if any(later_forms(rome_id(name)) for name in settings.get("trains", {})):
        rules.constant("gl-form", FORM)
    for place, name in enumerate(settings.get("trains", {}), start=1):
        kind = rome_id(name)
        rules.constant(f"gl-count-{place}", GOALS_OF_COUNTS + place)
        forms = [f"up-get-fact unit-type-count-total {kind} gl-count-{place}"]
        for form in sorted(later_forms(kind)):  # What he has upgraded counts against the limit as well.
            forms += [
                f"up-get-fact unit-type-count-total {form} gl-form",
                f"up-modify-goal gl-count-{place} g:+ gl-form",
            ]
        rules.rule(["true"], forms)
        due = [*ready, f"up-compare-goal gl-count-{place} g:< gl-wanted-{place}", f"can-train {kind}"]
        rules.rule([*due, *(waits if name in WARSHIPS else [])], [f"train {kind}"])


def _wood_of_the_landings(settings: Settings) -> list[str]:
    """Give what a warship waits for, so that the wood of a landing is not spent on it.

    Where the voyages are counted, the wood is kept until the last one has sailed. Without a count it is kept while he
    has no transport.
    """
    landing = settings.get("landing", {})
    if "wood" not in landing:
        return []
    if "times" in landing:
        done = "goal gl-landing-left 0"
    else:
        done = f"up-compare-goal gl-count-{list(settings.get('trains', {})).index('Light Transport') + 1} >= 1"
    return [f"or ({done}) (wood-amount >= {landing['wood']})"]


def _monument(plan: dict[str, int]) -> str:
    """Return the part of a script that begins one Wonder at its place."""
    rules = Rules()
    for name, value in {"gl-wonders": 45, "gl-monument-x": 85, "gl-monument-y": 86}.items():
        rules.constant(name, value)
    place = [f"set-goal gl-monument-x {plan['x']}", f"set-goal gl-monument-y {plan['y']}"]
    rules.rule(["true"], [*place, f"set-strategic-number sn-cap-civilian-builders {plan['builders']}", "disable-self"])
    rules.rule(["true"], ["up-get-fact building-type-count-total 276 gl-wonders"])
    rules.rule(["up-compare-goal gl-wonders >= 1"], ["disable-self"])
    due = ["up-compare-goal gl-time g:>= gl-monument-at", "up-compare-goal gl-wonders < 1"]
    rules.rule([*due, "up-pending-objects c: 276 < 1"], ["set-goal gl-holding 1"])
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


def _shipping(original: Original, player: Player, settings: Settings) -> Shipping:
    plan, landing = settings.get("landing"), None
    if plan is not None:
        goal = plan.get("goal")
        first, *others = _beaches(original, player, plan)
        chests = [each for each in player.objects if object_name(each.kind) == "War Chest"]
        harbour = (haven[0], haven[1]) if (haven := plan.get("harbour")) else None
        landing = Landing(
            beach=first,
            spare=others[0] if others else None,
            guards=plan.get("guards", 0),
            post=(int(chests[0].x), int(chests[0].y)) if chests else None,
            goal=(goal[0], goal[1]) if goal else camp(original),
            escort=plan.get("escort", False),
            harbour=harbour,
            waits=_waits(player, settings),
            first=0,  # The level sets the times and the size.
            pause=0,
            siege=plan.get("siege", 0),
            counted="times" in plan,
            near=plan.get("near", 30),
        )
        if start := boarding(player, harbour):
            shores = [first, *others[:1]]
            landing = replace(
                landing,
                inland=circle(original, player, shores, start),
                sails=max(landing.sails, *(voyage(original, player, start, each) for each in shores)),
            )
    return Shipping(landing, shore(original, player) if "fleet" in settings else (0, 0))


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
    if "helps_hard" in settings:
        far = f"set-strategic-number sn-enemy-sighted-response-distance {settings.get('helps_hard', 0)}"
        rules.rule([LEVELS["hard"]], [far, "disable-self"])


def _tells_its_level(settings: Settings, number: int) -> str:
    """Return the rules by which the triggers learn what the buildings of a player bring, or nothing."""
    rules = Rules()
    for place, fact in enumerate(LEVELS.values()) if gets_resources(settings) else ():
        rules.rule([fact], [f"set-signal {trickle_signal(place, number)}", "disable-self"])
    return "\n".join(rules.lines)


def general(
    settings: Settings, leads: Leader, stops: Sequence[tuple[int, int]] = (), ships: Shipping | None = None
) -> str:
    """Return the script of our general opponent with these settings. `stops` are the places that a scout looks for."""
    rules = Rules()
    _by_level(rules, settings)
    parts = [script("general/start"), "\n".join(rules.lines)]
    parts += _first(settings, ships)
    rules = Rules()
    if "attack" in settings:
        ready(rules, leads, settings)
    if "town" in settings:
        _saving(rules, settings)
        _keep_food(rules, settings["town"])
    if "scouts" in settings:
        search(rules, stops)
    _helps(rules, settings)
    parts.append("\n".join(rules.lines))
    if "town" in settings:
        rules = Rules()
        _town(rules, settings["town"])
        rules.rule([LEVELS["hard"]], [f"set-signal {HARD + leads.number}", "disable-self"])
        parts += [script("general/town"), "\n".join(rules.lines), script("general/flee")]
    parts.append(_tells_its_level(settings, leads.number))
    if "wonder" in settings.get("town", {}):
        parts.append(wonder(leads.number))
    if plan := settings.get("town", {}).get("monument"):
        parts.append(_monument(plan))
    rules = Rules()
    _army(rules, settings, leads.number)
    parts.append("\n".join(rules.lines))
    if "attack" in settings:
        parts += waves(leads, settings)
    if ships and (plan := settings.get("fleet")):
        parts.append(fleet(plan, ships.water))
    return in_numbers("\n".join(part.strip("\n") + "\n" for part in parts if part))


def has_town(player: Player, mission: str) -> bool:
    """Say whether a script of ours runs a town for an opponent, with villagers who gather."""
    return "town" in all_settings().get(mission, {}).get(str(player.number), {})


def _posts(player: Player, settings: Settings) -> dict[str, int]:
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


def script_for(original: Original, mission: str, number: int) -> str:
    """Return the script of an opponent, or the one that stands still when the file does not name him."""
    settings = all_settings().get(mission, {}).get(str(number))
    if settings is None:
        return script("still")
    player = original.players[number - 1]
    if posts := _posts(player, settings):
        settings = settings.copy()
        settings["posts"] = posts
    stops = way(original, player) if "scouts" in settings else []
    ships = _shipping(original, player, settings)
    leads = leader(original, player, mission)
    if ships.landing:
        spare = (ships.landing.spare,) if ships.landing.spare else ()
        by_land = settings.get("attack", {}).get("how") != "ships"
        cut = tuple(cut_off(original, player)) if by_land else ()
        leads = replace(leads, beaches=(ships.landing.beach, *spare), cut=cut)
    return general(settings, leads, stops, ships)
