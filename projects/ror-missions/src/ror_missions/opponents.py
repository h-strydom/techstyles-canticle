"""Writes the AI script of an opponent: our general opponent, with the settings of his mission in front.

`settings` says what the numbers are on each level, `waves` leads the attacks, `scouting` a scout, and `signals` what a
script waits for. Whoever is not in opponents.json stands still.
"""

from collections.abc import Sequence

from ror_missions.originals import Original, Player
from ror_missions.our_scripts import Rules, in_numbers, script
from ror_missions.scouting import search, way
from ror_missions.settings import SAVING_STEPS, Settings, Town, all_settings, numbers, rome_id
from ror_missions.signals import wonder
from ror_missions.waves import Leader, leader, ready, waves

# The commands count levels backwards: 4 is the easiest and -1 the hardest of all.
LEVELS = {"standard": "difficulty >= 3", "moderate": "difficulty == 2", "hard": "difficulty <= 1"}
# These have names of their own, because the originals do not hold them on every map.
RESEARCHES = {
    **{"Battle Axe": 63, "Wheel": 28, "Woodworking": 107, "Domestication": 81, "Gold Mining": 108, "Toolworking": 46},
    **{"Tool Age": 101, "Bronze Age": 102, "Iron Age": 103, "Leather Armor for Infantry": 40, "Improved Bow": 56},
    **{"Elephant Archers": 61, "War Elephants": 70},
    **{"Composite Bow": 57, "Broad Sword": 65, "Scout Ship": 3, "War Galley": 5},
    **{"Horse Archer": 60, "Chariot Archer": 59, "Cavalry": 69},
}
FIRST_VILLAGERS = 7  # So many come before everything else.
TOWN_FIRST = 6  # So many stand before a town that is left in peace trains a soldier.
GOALS_OF_COUNTS = 50  # The numbers of the goals from 51 on.
RESOURCES = ("food", "wood", "gold", "stone")


def _by_level(rules: Rules, settings: Settings) -> None:
    values = {level: numbers(level, settings) for level in LEVELS}
    for number, name in enumerate(values["moderate"], start=11):
        rules.constant(name, number)
    for level, fact in LEVELS.items():
        rules.rule([fact], [*(f"set-goal {name} {value}" for name, value in values[level].items()), "disable-self"])


def _saving(rules: Rules, settings: Settings) -> None:
    """Stop the villagers for what cannot wait: what the soldiers need first, and the soldiers of the next wave."""
    enough = f"up-compare-goal gl-villagers >= {FIRST_VILLAGERS}"
    for name in settings.get("researches", [])[:1]:
        rules.rule([enough, f"can-research {RESEARCHES[name]}"], [f"research {RESEARCHES[name]}"])
        rules.rule(
            [enough, f"up-research-status c: {RESEARCHES[name]} == research-available"],
            ["set-goal gl-saving 1", "set-goal gl-holding 1"],
        )
    if "attack" in settings:
        rules.rule(
            [
                enough,
                "up-compare-goal gl-time g:> gl-saves-from",
                "up-compare-goal gl-time g:<= gl-next-wave",
                "up-compare-goal gl-ready g:< gl-wave-size",
            ],
            ["set-goal gl-saving 1"],
        )


def _keep_food(rules: Rules, town: Town) -> None:
    """Keep the food for a goal of the mission: an eighth of it from the first minute on, and all of it at the end.

    What comes in above that he may spend, so his attacks go on. Whoever has lost most villagers replaces them first.
    He may not be done before the last minute either. So when only an eighth is missing, his villagers cut wood.
    """
    if "keeps_food" not in town:
        return
    amount = round(town["keeps_food"][0])
    rules.constant("gl-keeps-mark", 38)
    rules.rule(["true"], ["up-modify-goal gl-keeps-mark g:= gl-keeps-from"])
    for step in range(1, SAVING_STEPS + 1):
        rules.rule(
            [
                f"up-compare-goal gl-villagers >= {FIRST_VILLAGERS}",
                "up-compare-goal gl-time g:>= gl-keeps-mark",
                f"food-amount < {amount * step // SAVING_STEPS}",
            ],
            ["set-goal gl-saving 1", "set-goal gl-holding 1"],
        )
        rules.rule(["true"], ["up-modify-goal gl-keeps-mark g:+ gl-keeps-step"])
    nearly = amount * (SAVING_STEPS - 1) // SAVING_STEPS
    rules.rule(["true"], _gather(town.get("gather", [100, 0, 0, 0])))
    rules.rule(["up-compare-goal gl-time g:< gl-keeps-end", f"food-amount >= {nearly}"], _gather([0, 100, 0, 0]))


def _gather(shares: list[int]) -> list[str]:
    return [
        f"set-strategic-number sn-{name}-gatherer-percentage {part}"
        for name, part in zip(RESOURCES, shares, strict=True)
    ]


def _town(rules: Rules, town: Town) -> None:
    if "keeps_food" not in town:
        once = [] if "wonder" in town else ["disable-self"]  # Whoever builds a Wonder goes back to these shares.
        rules.rule(["true"], [*_gather(town.get("gather", [100, 0, 0, 0])), *once])
    for name, number in town.get("builds", {}).items():
        kind = rome_id(name)
        rules.rule([f"building-type-count-total {kind} < {number}", f"can-build {kind}"], [f"build {kind}"])
    for age in town.get("ages", {}):
        when = f"up-compare-goal gl-time g:>= gl-{age.lower().replace(' ', '-')}"
        rules.rule([when, f"can-research {RESEARCHES[age]}"], [f"research {RESEARCHES[age]}"])


def _army(rules: Rules, settings: Settings) -> None:
    """Train up to a number of each kind. A town that is not attacked has its first villagers before its soldiers."""
    for name in settings.get("researches", []):
        rules.rule([f"can-research {RESEARCHES[name]}"], [f"research {RESEARCHES[name]}"])
    # A town that never has six villagers waits for those that it can have on the easiest level.
    enough = min(TOWN_FIRST, numbers("standard", settings)["gl-villagers-wanted"])
    ready = (
        [
            f"or (up-compare-goal gl-villagers >= {enough}) (town-under-attack)",
            # Whoever saves for a goal still pays for the soldiers of his next attack, and saves what is beyond.
            "or (goal gl-holding 0) (up-compare-goal gl-ready g:< gl-wave-size)"
            if "keeps_food" in settings["town"]
            else "or (goal gl-holding 0) (town-under-attack)",
        ]
        if "town" in settings
        else []
    )
    for place, name in enumerate(settings.get("trains", {}), start=1):
        kind = rome_id(name)
        rules.constant(f"gl-count-{place}", GOALS_OF_COUNTS + place)
        rules.rule(["true"], [f"up-get-fact unit-type-count-total {kind} gl-count-{place}"])
        rules.rule(
            [*ready, f"up-compare-goal gl-count-{place} g:< gl-wanted-{place}", f"can-train {kind}"], [f"train {kind}"]
        )


def general(settings: Settings, leads: Leader, stops: Sequence[tuple[int, int]] = ()) -> str:
    """Return the script of our general opponent with these settings. `stops` are the places that a scout looks for."""
    rules = Rules()
    _by_level(rules, settings)
    parts = [script("general/start"), "\n".join(rules.lines)]
    rules = Rules()
    if "attack" in settings:
        ready(rules, leads, settings)
    if "town" in settings:
        _saving(rules, settings)
        _keep_food(rules, settings["town"])
    if "scouts" in settings:
        search(rules, stops)
    if "helps" in settings:
        far = f"set-strategic-number sn-enemy-sighted-response-distance {settings.get('helps', 0)}"
        rules.rule(["true"], [far, "disable-self"])
    if "helps_hard" in settings:
        far = f"set-strategic-number sn-enemy-sighted-response-distance {settings.get('helps_hard', 0)}"
        rules.rule([LEVELS["hard"]], [far, "disable-self"])
    parts.append("\n".join(rules.lines))
    if "town" in settings:
        rules = Rules()
        _town(rules, settings["town"])
        parts += [script("general/town"), "\n".join(rules.lines), script("general/flee")]
    if "wonder" in settings.get("town", {}):
        parts.append(wonder(leads.number))
    rules = Rules()
    _army(rules, settings)
    parts.append("\n".join(rules.lines))
    if "attack" in settings:
        parts += waves(leads, settings)
    return in_numbers("\n".join(part.strip("\n") + "\n" for part in parts if part))


def has_town(player: Player, mission: str) -> bool:
    """Say whether a script of ours runs a town for an opponent, with villagers who gather."""
    return "town" in all_settings().get(mission, {}).get(str(player.number), {})


def script_for(original: Original, mission: str, number: int) -> str:
    """Return the script of an opponent, or the one that stands still when the file does not name him."""
    settings = all_settings().get(mission, {}).get(str(number))
    if settings is None:
        return script("still")
    player = original.players[number - 1]
    stops = way(original, player) if "scouts" in settings else []
    return general(settings, leader(original, player, mission), stops)
