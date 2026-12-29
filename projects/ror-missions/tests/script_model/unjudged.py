"""What the model cannot judge, each with the reason. Nothing else is left out of a check."""

FAR_TARGETS = "His attack waits to see villagers within 30 tiles. The one spot of the model's person lies farther."
ABOARD = (
    "A landing takes only who stands farther from home than his guards. Where soldiers gather is too rough in "
    "the model to say who that is."
)
STEPS_BACK = "A skirmisher who is told to shoot and stands too near is told to step back in the same pass. It is meant."

# Opponent and check.
CANNOT = {
    ("yamato-4.2", "attack first"): FAR_TARGETS,
    ("glory-of-greece-5.2", "landing first"): ABOARD,
    ("the-first-punic-war-2.2", "landing first"): ABOARD,
    ("reign-of-the-hittites-2.4", "orders"): STEPS_BACK,
}

# Faults that stood before the second round of repairs (at 9ea7912) and still stand. They are not yet understood well
# enough to be judged as the model's own, and they are left out so that a new one is seen.
NOBODY = "After his first landing nobody is near his ship to board, and no other follows. #4312."
OPEN = {
    ("ave-caesar-1.3", "landing goes on"): NOBODY,
    ("the-rise-of-rome-2.2", "landing goes on"): NOBODY,
    ("voices-of-babylon-2.4", "landing goes on"): NOBODY,
    ("enemies-of-rome-1.3", "called"): "A Cavalry that stands 20 tiles off gets no order. #4312.",
    ("yamato-6.2", "orders"): "One Improved Bowman gets the order of an errand and that of a wave in one pass. #4312.",
}

# Words of our scripts that the model does not know: buildings, the economy, research, the town under attack and the
# signals that a script gives to triggers. A fact of these is never true and an action does nothing. A new word has to
# be taught to the model or added here.
LEFT_OUT = frozenset(
    {
        "set-strategic-number",
        "up-get-threat-data",
        "build",
        "building-type-count-total",
        "can-build",
        "dropsite-min-distance",
        "housing-headroom",
        "population-headroom",
        "up-build",
        "up-filter-status",
        "up-find-resource",
        "up-pending-objects",
        "up-pending-placement",
        "up-reset-placement",
        "up-timer-status",
        "town-under-attack",
        "can-research",
        "research",
        "strategic-number",
        "up-modify-sn",
        "set-signal",
        "up-research-status",
        "up-assign-builders",
        "building-type-count",
        "up-lerp-tiles",
    }
)
