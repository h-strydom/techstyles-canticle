"""What each site gives its holder. The names starting with "c" are constants of XS.

Every gift has its exact way back. The first numbers are the owner's, of 2026-12-31, and none was seen in the game.
A share of hit points is added as a number of points, worked out from what the unit has when the site is taken, and
that number is taken back. So a technology that adds points while the site is held keeps all of them.
"""

from dataclasses import dataclass

MONUMENT_A_MINUTE, MONUMENT_ROOM = 60, 50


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


def _added(target: str, what: str, amount: float) -> Gift:
    return Gift("cAddAttribute", target, what, amount, -amount)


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
    Site("cavalry-archers", "+1 range: Cavalry Archers", (_added("cCavalryArcherClass", "cMaxRange", 1),)),
    Site("stone", "+10 stone a minute", trickle=("cAttributeStone", 10)),
    Site("siege", "+5% hit points: Siege Weapons", share=Share("siege", 0.05)),
    Site("infantry", "+5% hit points: Infantry", share=Share("infantry", 0.05)),
    Site("gold", "+10 gold a minute", trickle=("cAttributeGold", 10)),
    Site("wood", "+10 wood a minute", trickle=("cAttributeWood", 10)),
    Site("food", "+10 food a minute", trickle=("cAttributeFood", 10)),
)
BY_ID = {site.id: number for number, site in enumerate(SITES)}
