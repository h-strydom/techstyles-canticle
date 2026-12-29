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
CLASSES = ("archery-class", "cavalry-archer-class", "slinger-class")
GOALS = {"gl-bows": 443, "gl-others": 444}


def _walks(settings: Settings) -> bool:
    """Say whether he sends soldiers over land, on foot or out of a ship."""
    attack = settings.get("attack", {})
    by_land = bool(attack) and attack.get("how", "") == ""
    return by_land or "landing" in settings


def _stays(settings: Settings, kind: str) -> bool:
    return kind.lower() in settings.get("attack", {}).get("stays", [])


def _can(settings: Settings, player: Player, kind: str) -> bool:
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
        if _can(found, player, kind):
            return found
    return settings


def wanted_at_home(rules: Rules, settings: Settings, stays: Sequence[str], size: str) -> list[str]:
    """Count who stands at home and shoots, and give what a wave waits for: one of them, or the end of its patience.

    Where the wave picks the nearest of all, `gl-others` says how many of the others fit beside those who shoot.
    """
    if not _walks(settings) or not any(kind in SHOOT for kind in settings.get("trains", {})):
        return []
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    rules.rule(
        ["true"],
        [
            "up-full-reset-search",
            *(f"up-find-local c: {kind} c: 240" for kind in CLASSES),
            *stays,
            "up-get-search-state gl-found",
            "up-modify-goal gl-bows g:= gl-found",
        ],
    )
    if settings.get("attack", {}).get("nearest"):
        third = [f"up-modify-goal gl-others g:= {size}", "up-modify-goal gl-others c:+ 2"]
        third += ["up-modify-goal gl-others c:/ 3", "up-modify-goal gl-others g:min gl-bows"]
        rules.rule(["true"], [*third, "up-modify-goal gl-others c:* -1", f"up-modify-goal gl-others g:+ {size}"])
    return ["or (up-compare-goal gl-bows > 0) (up-compare-goal gl-time g:>= gl-late)"]


def nearest(settings: Settings, stays: Sequence[str]) -> list[str]:
    """Sort a pick by who is nearest to the camp, and keep places for those who shoot, wherever they stand."""
    found = ["up-set-target-point gl-camp-x", "up-clean-search search-local object-data-distance search-order-asc"]
    if not any(kind in SHOOT for kind in settings.get("trains", {})):
        return found
    finds = [f"up-find-local c: {kind} c: 240" for kind in CLASSES]
    return [*found, "up-remove-objects search-local object-data-index g:>= gl-others", *finds, *stays]
