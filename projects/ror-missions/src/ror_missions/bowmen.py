"""Every wave brings soldiers who shoot: what an opponent trains, and what a wave waits for.

About a third of an army shoots. Who trains no such soldier trains Bowmen, and builds the Archery Range for them,
or Slingers where the mission allows no Range. Who trains too few of them trains more. The waves keep their minutes
and sizes: a wave shares its places after who stands at home, so only the mix changes. Who trains no soldiers at all
is left as he is, as is who sends only ships.
"""

from collections.abc import Sequence

from ror_missions.camps import BUILDINGS
from ror_missions.conversion import civilization, switched
from ror_missions.limits import trainable
from ror_missions.names import object_name
from ror_missions.originals import AGES, Player
from ror_missions.our_scripts import Rules
from ror_missions.settings import RESEARCHES, Settings, rome_id
from ror_missions.written import Taker

SHOOT = frozenset({"Bowman", "Improved Bowman", "Composite Bowman", "Slinger", "Elephant Archer"}) | frozenset(
    {"Chariot Archer", "Horse Archer", "Heavy Horse Archer"}
)
# Not soldiers who stand in a wave by land.
BESIDE = frozenset({"Scout Ship", "War Galley", "Light Transport", "Fishing Boat", "Priest"}) | frozenset(
    {"Stone Thrower", "Catapult", "Ballista"}
)
MADE_AT = (("Bowman", "Archery Range"), ("Slinger", "Barracks"))  # The first that he can have.
ANY_TOWN = ("House", "Storage Pit", "Granary", "Farm")  # The general town script builds these.
AT_A_TIME = 19  # A rule holds 20 facts and actions, and one of them is its fact.
CLASSES = ("archery-class", "cavalry-archer-class", "slinger-class")
GOALS = {"gl-bows": 127, "gl-others": 128}


def _walks(settings: Settings) -> bool:
    """Say whether he sends soldiers over land, on foot or out of a ship."""
    attack = settings.get("attack", {})
    by_land = bool(attack) and attack.get("how", "") == ""
    return by_land or "landing" in settings


def _picked(settings: Settings) -> bool:
    """Say whether his waves are picked among soldiers on land, and some of those whom he trains shoot."""
    return not settings.get("attack", {}).get("how") and any(kind in SHOOT for kind in settings.get("trains", {}))


def _stays(settings: Settings, kind: str) -> bool:
    return kind.lower() in settings.get("attack", {}).get("stays", [])


def can_train(settings: Settings, player: Player, kind: str) -> bool:
    """See whether he comes to train a kind, with what stands, what he builds and what he researches."""
    town = settings.get("town", {})
    taker = Taker(
        name=player.name,
        human=False,
        civilization=civilization(player.civilization),
        buildings_of=civilization(player.civilization),
        age=AGES.index(player.age),
        stock=(0, 0, 0, 0),
        population=player.population,
        stances=(),
        without_units=(),
        without_buildings=switched(player.switched_off, "buildings"),
        without_technologies=switched(player.switched_off, "technologies"),
    )
    named = {object_name(thing.kind) for thing in player.objects}
    standing = [rome_id(name) for name in named if name in BUILDINGS or name == "Villager"]
    builds = [rome_id(name) for name in (*town.get("builds", {}), *(ANY_TOWN if "town" in settings else ()))]
    asked = [*settings.get("researches", []), *town.get("ages", {})]
    return rome_id(kind) in trainable(taker, standing, builds, [RESEARCHES[name] for name in asked])


def with_bowmen(settings: Settings, player: Player) -> Settings:
    """Return the settings with soldiers who shoot."""
    trains = settings.get("trains", {})
    leave = {kind for kind in trains if kind in SHOOT and not _stays(settings, kind)}
    others = sum(number for kind, number in trains.items() if kind not in BESIDE | leave)
    if not _walks(settings) or not others:
        return settings
    share = (others + 1) // 2  # A third of all of them.
    if following := "follows" in settings.get("attack", {}):
        share = 1  # All go at once: one who shoots takes the place of one other, so a wave stays as large.
    if shooting := [kind for kind in trains if kind in leave]:
        short = share - sum(trains[kind] for kind in shooting)
        if short <= 0:
            return settings
        return {**settings, "trains": {**trains, shooting[0]: trains[shooting[0]] + short}}
    for kind, maker in MADE_AT:
        found = settings.copy()
        if town := settings.get("town"):
            builds = town.get("builds", {})
            found["town"] = {**town, "builds": {**builds, maker: builds.get(maker, 1)}}
        found["trains"] = {kind: share, **trains}  # In front, so that food goes to them first.
        if following:
            most = max(trains, key=lambda each: trains[each])
            found["trains"][most] -= share
        if can_train(found, player, kind):
            return found
    return settings


def shooters_first(kinds: Sequence[str]) -> tuple[str, ...]:
    """Give those who shoot the first places of a wave that shares them: the smallest holds one of them."""
    return tuple(sorted(kinds, key=lambda kind: kind not in CLASSES))


def room_for_one(settings: Settings, stays: Sequence[str]) -> list[str]:
    """Keep a place for one who shoots. Siege weapons and Scouts alone filled the smallest waves."""
    if not _picked(settings):
        return []
    return [*stays, "up-remove-objects search-local object-data-index g:>= gl-others"]


def spared_wait(settings: Settings, kind: str, wait: str) -> str:
    """Give what a kind waits for whose soldiers beyond the next wave wait. Few who shoot at home do not wait."""
    if kind not in SHOOT or not _picked(settings):
        return wait
    # By its number: the script names the goal further down.
    return f"or (up-compare-goal {GOALS['gl-bows']} < 3) ({wait})"


def _parts(actions: Sequence[str]) -> list[list[str]]:
    """Cut a long search into rules. A point and what is asked of it stay in one, and what was found stays."""
    parts, start = list[list[str]](), 0
    while start < len(actions):
        end = start + AT_A_TIME
        end -= end < len(actions) and actions[end - 1].startswith("up-set-target-point")
        parts.append(list(actions[start:end]))
        start = end
    return parts


def wanted_at_home(rules: Rules, settings: Settings, stays: Sequence[str], size: str) -> list[str]:
    """Count who stands at home and shoots, and give what a wave waits for: one of them, or the end of its patience."""
    # Where all go after a thing at once, a wave keeps its minute: who shoots goes with it when he is there.
    if not _picked(settings) or "follows" in settings.get("attack", {}):
        return []
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    count = [
        "up-full-reset-search",
        *(f"up-find-local c: {kind} c: 240" for kind in CLASSES),
        *stays,
        "up-get-search-state gl-found",
        "up-modify-goal gl-bows g:= gl-found",
    ]
    for part in _parts(count):
        rules.rule(["true"], part)
    # `gl-others` is the size without the places that those who shoot take for sure: one, and where the nearest of
    # all are picked, a third of the wave.
    kept = ["up-modify-goal gl-others c:min 1"]
    if settings.get("attack", {}).get("nearest"):
        kept = ["up-modify-goal gl-others g:= " + size, "up-modify-goal gl-others c:+ 2"]
        kept += ["up-modify-goal gl-others c:/ 3", "up-modify-goal gl-others g:min gl-bows"]
    else:
        kept.insert(0, "up-modify-goal gl-others g:= gl-bows")
    rules.rule(["true"], [*kept, "up-modify-goal gl-others c:* -1", f"up-modify-goal gl-others g:+ {size}"])
    # A wave waits only for one who is on the way. With none alive and none in training, nobody is: whoever trains
    # them only in a later age sent his waves a whole pause late (#4310).
    nobody = [f"unit-type-count-total {kind} < 1" for kind in CLASSES]
    rules.rule(["goal gl-bows 0", *nobody], ["set-goal gl-bows 1"])
    return ["or (up-compare-goal gl-bows > 0) (up-compare-goal gl-time g:>= gl-late)"]


def nearest(settings: Settings, stays: Sequence[str]) -> list[str]:
    """Sort a pick by who is nearest to the camp, and keep places for those who shoot, wherever they stand."""
    found = ["up-set-target-point gl-camp-x", "up-clean-search search-local object-data-distance search-order-asc"]
    if not _picked(settings):
        return found
    stay = settings.get("attack", {}).get("stays", [])
    finds = [f"up-find-local c: {kind} c: 240" for kind in CLASSES if kind.removesuffix("-class") not in stay]
    return [*found, "up-remove-objects search-local object-data-index g:>= gl-others", *finds, *stays]
