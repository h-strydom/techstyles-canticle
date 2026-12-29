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
# `gl-watch-x` is a point, so it takes two goals.
GOALS = {
    "gl-watch-lack": 485,
    "gl-watch-x": 486,
    "gl-watch-y": 487,
    "gl-watch-stands": 488,
    "gl-watch-found": 323,
    "gl-watch-mark": 327,
    "gl-watch-asked": 397,
}
NEAR = 10  # Tiles. So near to the thing a guard stands at it.


def guards_of(settings: Settings) -> int:
    """Give how many stand guard. Archers on horses have rules of their own."""
    if settings.get("attack", {}).get("how") == "skirmish":
        return 0
    if raids := settings.get("raids"):
        return raids["keep"]
    # Whom a landing leaves at home is a guard like the others: marked, and nobody of a wave or a ship.
    return max(settings.get("guards", 0), settings.get("landing", {}).get("guards", 0))


def spares(settings: Settings) -> list[str]:
    """Return what leaves the guards out of a search for a wave. A wave that goes after a stolen thing takes them."""
    if not guards_of(settings) or "follows" in settings.get("attack", {}):
        return []
    return ["up-remove-objects search-local object-data-group-flag g:== gl-guard-mark"]


def sentry_names(rules: Rules, settings: Settings) -> None:
    """Name the goals. They stand before the rules that count who may leave."""
    if guards_of(settings):
        for name, goal in GOALS.items():
            rules.constant(name, goal)


def _release(rules: Rules, marked: list[str]) -> None:
    """Free one marked guard a pass while there are more than asked for.

    He was marked before those who never leave had come, and for good he was missing in every wave (yellow of the Raid).
    """
    # A pass after the group, when the game counts it.
    rules.rule(["goal gl-watch-mark 2"], ["up-modify-group-flag 0 c: guard", "set-goal gl-watch-mark 0"])
    extra = [*marked, "up-remove-objects search-local object-data-index c:>= 1", "up-create-group 0 0 c: guard"]
    rules.rule(["up-compare-goal gl-watch-lack < 0"], [*extra, "set-goal gl-watch-mark 2"])


def sentries(rules: Rules, settings: Settings) -> None:
    """Add the rules that mark the guards. They stand after those that count who may leave."""
    number = guards_of(settings)
    if not number or not ("attack" in settings or "landing" in settings):
        return
    rules.rule(["true"], ["set-goal gl-watch-mark 0", "disable-self"])
    # Were a man without a mark read as theirs, everybody would be found, and then the number that is left out stays
    # one that nobody has, so that the waves leave as if there were no guards. It is asked once, in the first pass in
    # which a soldier stands, before anybody is marked.
    rules.rule(["true"], ["set-goal gl-watch-asked 0", "set-goal gl-watch-found 0", "disable-self"])
    everybody = ["up-full-reset-search", *SOLDIERS, "up-get-search-state gl-watch-found"]
    rules.rule(["goal gl-watch-asked 0"], everybody)
    first = ["goal gl-watch-asked 0", "up-compare-goal gl-watch-found > 0"]
    rules.rule(first, ["set-goal gl-watch-asked 1"])
    look = ["up-full-reset-search", *SOLDIERS, "up-remove-objects search-local object-data-group-flag c:!= guard"]
    rules.rule(["goal gl-watch-asked 1"], [*look, "up-get-search-state gl-watch-found"])
    none = ["goal gl-watch-asked 1", "up-compare-goal gl-watch-found < 1"]
    rules.rule(none, ["set-goal gl-guard-mark guard"])
    rules.rule(["goal gl-watch-asked 1"], ["set-goal gl-watch-asked 2"])
    # A pass after the group, when the game counts it. This stands first, so that the count below sees them.
    rules.rule(["goal gl-watch-mark 1"], ["up-modify-group-flag 1 c: guard", "set-goal gl-watch-mark 0"])
    # Whoever never leaves guards already, so so many fewer of the others are marked.
    stays = [f"{name}-class" for name in settings.get("attack", {}).get("stays", [])]
    free = [search for search in SOLDIERS if search.split()[2] not in stays]
    lack = [f"set-goal gl-watch-lack {number}"]
    if stays:
        kept = [f"up-find-local c: {name} c: 40" for name in stays]
        rules.rule(["true"], ["up-full-reset-search", *kept, "up-get-search-state gl-watch-found", *lack])
        rules.rule(["true"], ["up-modify-goal gl-watch-lack g:- gl-watch-found"])
        lack = []
    count = ["up-full-reset-search", *free, "up-remove-objects search-local object-data-group-flag g:!= gl-guard-mark"]
    minus = "up-modify-goal gl-watch-lack g:- gl-watch-found"
    rules.rule(["true"], [*count, "up-get-search-state gl-watch-found", *lack, minus])
    if stays:
        _release(rules, count)
    rules.rule(["true"], ["up-modify-goal gl-watch-lack c:max 0"])
    rules.rule(["true"], ["up-copy-point gl-watch-x gl-home-x", "set-goal gl-watch-stands 0"])
    for thing in THINGS:
        rules.rule(["true"], ["up-full-reset-search", f"up-find-local c: {rome_id(thing)} c: 1"])
        found = ["up-get-point position-object gl-watch-x", "set-goal gl-watch-stands 1"]
        rules.rule(["goal gl-watch-stands 0", "up-set-target-object search-local c: 0"], found)
    nearest = ["up-set-target-point gl-watch-x", "up-clean-search search-local object-data-distance search-order-asc"]
    chosen = [
        "up-full-reset-search",
        *free,
        "up-remove-objects search-local object-data-group-flag > 0",
        "up-remove-objects search-local object-data-group-flag g:== gl-guard-mark",
        # `hero` is named where waves are picked (waves.py), and nobody else needs it.
        *(["up-remove-objects search-local object-data-type == hero"] if "attack" in settings else []),
        *nearest,
        "up-remove-objects search-local object-data-index g:>= gl-watch-lack",
        "up-create-group 0 0 c: guard",
        "set-goal gl-watch-mark 1",
    ]
    rules.rule(["up-compare-goal gl-watch-lack > 0"], chosen)
    walk = [
        *count,
        "up-remove-objects search-local object-data-action != -1",
        "up-set-target-point gl-watch-x",
        f"up-remove-objects search-local object-data-distance c:<= {NEAR}",
        "up-target-point gl-watch-x action-move -1 -1",
    ]
    rules.rule(["goal gl-watch-stands 1"], walk)
    # Where a thing stands they are not called to the posts, or the two would order them to and fro.
    rules.rule(["goal gl-watch-stands 1"], ["up-modify-goal gl-stay-mark g:= gl-guard-mark"])
