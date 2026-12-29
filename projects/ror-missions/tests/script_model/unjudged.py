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
