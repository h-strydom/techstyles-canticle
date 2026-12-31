"""Reads from the map where the transport and the fleet of an opponent go."""

import math
from dataclasses import dataclass, replace

from ror_missions.landing import Landing, reach
from ror_missions.originals import Original, Player
from ror_missions.settings import Settings, Transport
from ror_missions.shores import (
    APART,
    aside,
    beaches,
    boarding,
    camp,
    circle,
    cut_off,
    firing,
    looks,
    moored,
    offshore,
    shore,
    voyage,
)
from ror_missions.signals import MOVED, WAR, signal
from ror_missions.two_shores import Shore


@dataclass(frozen=True)
class Shipping:
    """Where a transport lands and a fleet goes. The map tells it, and only who has one of them needs it."""

    landing: Landing | None = None
    water: tuple[int, int] = (0, 0)


def shipping(original: Original, player: Player, settings: Settings, *, brisk: bool) -> Shipping:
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
        if escorts and start:
            landing = replace(landing, aside=aside(original, player, start))
        if plan.get("both_shores") and "other" in plan:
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


def alone(player: Player, landing: Landing, *, wet: bool) -> Landing:
    """Say in a landing whether only a ship brings him to its goal: over the water, where nothing of his stands."""
    far = reach(landing)
    near = any(math.dist((each.x, each.y), landing.goal) <= far for each in player.objects)
    return replace(landing, ships_only=wet and not near)
