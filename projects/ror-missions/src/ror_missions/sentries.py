"""Who stands guard is a person, not a number (#4316).

At the start as many soldiers as the settings say are marked, those nearest to the thing that they guard: a Wonder, a
War Chest, an Artifact or Ruins, and without one their home. No wave, landing or raid picks a marked one. When one has
died, the nearest free soldier takes his place and walks there.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings, rome_id

THINGS = ("War Chest", "Artifact", "Ruins", "Wonder")
SOLDIERS = tuple(
    f"up-find-local c: {name}-class c: 40" for name in ("cavalry-archer", "cavalry", "infantry", "archery", "slinger")
)
# `gl-sentry-x` is a point, so it takes two goals.
GOALS = {"gl-sentry-lack": 485, "gl-sentry-x": 486, "gl-sentry-y": 487, "gl-sentry-stands": 488}
NEAR = 10  # Tiles. So near to the thing a guard stands at it.


def guards_of(settings: Settings) -> int:
    """Give how many stand guard. Archers on horses have rules of their own."""
    if settings.get("attack", {}).get("how") == "skirmish":
        return 0
    return raids["keep"] if (raids := settings.get("raids")) else settings.get("guards", 0)


def spares(settings: Settings) -> list[str]:
    """Return what leaves the guards out of a search for a wave. A wave that goes after a stolen thing takes them."""
    if not guards_of(settings) or "follows" in settings.get("attack", {}):
        return []
    return ["up-remove-objects search-local object-data-group-flag == guard"]


def sentry_names(rules: Rules, settings: Settings) -> None:
    """Name the goals. They stand before the rules that count who may leave."""
    if guards_of(settings):
        for name, goal in GOALS.items():
            rules.constant(name, goal)


def sentries(rules: Rules, settings: Settings) -> None:
    """Add the rules that mark the guards. They stand after those that count who may leave."""
    number = guards_of(settings)
    if not number or not ("attack" in settings or "landing" in settings):
        return
    # Whoever never leaves guards already, so so many fewer of the others are marked.
    stays = [f"{name}-class" for name in settings.get("attack", {}).get("stays", [])]
    free = [search for search in SOLDIERS if search.split()[2] not in stays]
    lack = [f"set-goal gl-sentry-lack {number}"]
    if stays:
        kept = [f"up-find-local c: {name} c: 40" for name in stays]
        rules.rule(["true"], ["up-full-reset-search", *kept, "up-get-search-state gl-found", *lack])
        rules.rule(["true"], ["up-modify-goal gl-sentry-lack g:- gl-found"])
        lack = []
    count = ["up-full-reset-search", *free, "up-remove-objects search-local object-data-group-flag != guard"]
    minus = ["up-modify-goal gl-sentry-lack g:- gl-found", "up-modify-goal gl-sentry-lack c:max 0"]
    rules.rule(["true"], [*count, "up-get-search-state gl-found", *lack, *minus])
    rules.rule(["true"], ["up-copy-point gl-sentry-x gl-home-x", "set-goal gl-sentry-stands 0"])
    for thing in THINGS:
        rules.rule(["true"], ["up-full-reset-search", f"up-find-local c: {rome_id(thing)} c: 1"])
        found = ["up-get-point position-object gl-sentry-x", "set-goal gl-sentry-stands 1"]
        rules.rule(["goal gl-sentry-stands 0", "up-set-target-object search-local c: 0"], found)
    nearest = ["up-set-target-point gl-sentry-x", "up-clean-search search-local object-data-distance search-order-asc"]
    chosen = [
        "up-full-reset-search",
        *free,
        "up-remove-objects search-local object-data-group-flag > 0",
        "up-remove-objects search-local object-data-type == hero",
        *nearest,
        "up-remove-objects search-local object-data-index g:>= gl-sentry-lack",
        "up-create-group 0 0 c: guard",
        "up-modify-group-flag 1 c: guard",
    ]
    rules.rule(["up-compare-goal gl-sentry-lack > 0"], chosen)
    walk = [
        *count,
        "up-remove-objects search-local object-data-action != -1",
        "up-set-target-point gl-sentry-x",
        f"up-remove-objects search-local object-data-distance c:<= {NEAR}",
        "up-target-point gl-sentry-x action-move -1 -1",
    ]
    rules.rule(["goal gl-sentry-stands 1"], walk)
