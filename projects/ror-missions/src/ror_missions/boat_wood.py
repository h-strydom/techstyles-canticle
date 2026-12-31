"""Keeps the wood of a transport for whoever lands and has no `wood` of his own for it (#4312).

His warships come from the same Dock and cost as much, and he loses them in his attacks: the turn of the transport
never came (Babylon 2). From shortly before a landing is due, and while no transport stands, his warships and farms
leave the wood alone. In stretches: where he cannot build one he is not stopped for good.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings, rome_id

SOON = 180  # Seconds before a landing from which on the wood is kept.
STRETCH = 240  # Seconds for which it is kept, and as long again not.
# What a warship waits for: enough for a transport and for itself, or no transport is due.
WAIT = "or (goal gl-boat-wood 0) (wood-amount >= 300)"


def keeps(settings: Settings) -> bool:
    """Say whether he needs these rules. Whoever names the wood of his landing keeps it from the start."""
    landing = settings.get("landing")
    return landing is not None and "wood" not in landing


def wood_of_the_landings(settings: Settings) -> list[str]:
    """Give what a warship or a Ballista waits for, so that the wood of a landing is not spent on it.

    It is kept while he has no transport.
    """
    landing = settings.get("landing", {})
    if "wood" not in landing:
        return [WAIT] if keeps(settings) else []
    done = f"up-compare-goal gl-count-{list(settings.get('trains', {})).index('Light Transport') + 1} >= 1"
    return [f"or ({done}) (wood-amount >= {landing['wood']})"]


def until_the_transport(settings: Settings) -> list[str]:
    """Give what a Market, a Siege Workshop and the farms wait for, so that the first transport is built before them."""
    landing = settings.get("landing", {})
    if "wood" not in landing or not landing.get("keeps_yards"):
        return []
    return [f"or (unit-type-count-total {rome_id('Light Transport')} >= 1) (wood-amount >= {landing['wood']})"]


def boat_wood(rules: Rules, settings: Settings) -> None:
    """Write the rules that say in `gl-boat-wood` whether the wood is kept now."""
    if not keeps(settings):
        return
    for name, goal in {"gl-boat-wood": 428, "gl-boat-soon": 429, "gl-boat-until": 431, "gl-boat-next": 432}.items():
        rules.constant(name, goal)
    start = ["set-goal gl-boat-wood 0", "set-goal gl-boat-until 0", "set-goal gl-boat-next 0"]
    rules.rule(["true"], [*start, "disable-self"])
    none = f"unit-type-count-total {rome_id('Light Transport')} < 1"
    rules.rule(["true"], ["up-modify-goal gl-boat-soon g:= gl-time", f"up-modify-goal gl-boat-soon c:+ {SOON}"])
    begin = [
        none,
        # The minute of the next landing, which the part of the landing keeps.
        "up-compare-goal gl-landing-at > 0",
        "up-compare-goal gl-boat-soon g:>= gl-landing-at",
        "up-compare-goal gl-time g:>= gl-boat-next",
    ]
    until = [f"up-modify-goal gl-boat-until {each}" for each in ("g:= gl-time", f"c:+ {STRETCH}")]
    later = [f"up-modify-goal gl-boat-next {each}" for each in ("g:= gl-boat-until", f"c:+ {STRETCH}")]
    rules.rule(begin, [*until, *later])
    rules.rule(["true"], ["set-goal gl-boat-wood 0"])
    rules.rule([none, "up-compare-goal gl-time g:< gl-boat-until"], ["set-goal gl-boat-wood 1"])
