"""What each site gives its holder. The names starting with "c" are constants of XS.

Every gift has its exact way back. The first numbers are the owner's, of 2026-12-31, and none was seen in the game.
A share of hit points is added as a number of points, worked out from what the unit has when the site is taken, and
that number is taken back. So a technology that adds points while the site is held keeps all of them.

The ruins for range and for hit points come once for each group of units that one can be for, and a map takes one of
them (`pick.py`). The groups are those of `civs/data/groups.json`. None is for ships, as no map has water yet. What is
set on a unit of the game holds for those made later too.
"""

from dataclasses import dataclass

from crucible.civs.load import load

MONUMENT_A_MINUTE, MONUMENT_ROOM = 60, 50
RANGE, HEALTH = "range", "health"
# Of the Siege Weapons, those that hit what stands beside them, or nothing: range would be nothing to them, or odd.
NO_RANGE = ("Ram", "Siege Tower", "Petard", "Flaming Camel", "Armored Elephant", "Siege Elephant")


@dataclass(frozen=True)
class Gift:
    """One `xsEffectAmount` and the one that undoes it."""

    effect: str
    target: str
    what: str
    give: float
    take: float


@dataclass(frozen=True)
class Share:
    """A part of their hit points for a group of units (`civs/data/groups.json`)."""

    group: str
    part: float


@dataclass(frozen=True)
class Site:
    """`words` say the bonus, the number first and the group exactly. `trickle` is a resource and an amount a minute."""

    id: str
    words: str
    gifts: tuple[Gift, ...] = ()
    trickle: tuple[str, float] | None = None
    monument: bool = False
    share: Share | None = None
    cut: float = 0.0  # What a Villager costs in food for the holder, as a part of it. 0: nothing changes.
    kind: str = ""  # What a map has one of, before it has two: `range` and `health` come for several groups.


def _added(target: str, what: str, amount: float) -> Gift:
    return Gift("cAddAttribute", target, what, amount, -amount)


def _units(*groups: str, but: tuple[str, ...] = ()) -> list[int]:
    catalogue = load()
    names = (name for group in groups for name in catalogue.groups[group].things)
    return sorted({unit for name in names if not any(part in name for part in but) for unit in catalogue.things[name]})


def _range(of: str, words: str, targets: list[str]) -> Site:
    gifts = tuple(_added(target, "cMaxRange", 1) for target in targets)
    return Site(f"{RANGE}-{of}", f"+1 range: {words}", gifts, kind=RANGE)


def _health(of: str, group: str, words: str) -> Site:
    return Site(f"{HEALTH}-{of}", f"+5% hit points: {words}", share=Share(group, 0.05), kind=HEALTH)


def _ranges() -> tuple[Site, ...]:
    return (
        _range("cavalry-archers", "Cavalry Archers", ["cCavalryArcherClass"]),
        _range("foot-archers", "Foot Archers", [str(unit) for unit in _units("foot_archers")]),
        _range("siege", "Siege Weapons, except Rams", [str(unit) for unit in _units("siege", but=NO_RANGE)]),
        _range("towers", "Towers and Castles", [str(unit) for unit in _units("towers", "castles")]),
    )


def _monument(resource: str) -> Site:
    return Site(
        f"monument-{resource}",
        f"+{MONUMENT_A_MINUTE} {resource} a minute and +{MONUMENT_ROOM} population room",
        (Gift("cModResource", "cAttributePopulationCap", "cAttributeAdd", MONUMENT_ROOM, -MONUMENT_ROOM),),
        (f"cAttribute{resource.title()}", MONUMENT_A_MINUTE),
        monument=True,
    )


RESOURCES = ("food", "wood", "stone", "gold")
SITES = (
    *(_monument(resource) for resource in RESOURCES),
    Site("villagers", "-5 food cost: Villagers", cut=45 / 50),  # a factor, so that the cap can count it
    Site("stone", "+10 stone a minute", trickle=("cAttributeStone", 10)),
    *_ranges(),
    _health("infantry", "infantry", "Infantry"),
    _health("foot-archers", "foot_archers", "Foot Archers"),
    _health("cavalry", "cavalry", "Cavalry"),
    _health("siege", "siege", "Siege Weapons"),
    _health("villagers", "villagers", "Villagers"),
    _health("monks", "monks", "Monks"),
    Site("gold", "+10 gold a minute", trickle=("cAttributeGold", 10)),
    Site("wood", "+10 wood a minute", trickle=("cAttributeWood", 10)),
    Site("food", "+10 food a minute", trickle=("cAttributeFood", 10)),
)
BY_ID = {site.id: number for number, site in enumerate(SITES)}
