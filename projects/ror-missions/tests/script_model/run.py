"""Plays one opponent in all the ways in which he is judged."""

from dataclasses import dataclass, replace

from script_model.judge import judge
from script_model.kinds import VILLAGER
from script_model.opponents import LEVELS, Opponent, opponent
from script_model.play import TOLD, play
from script_model.state import Assumptions

# The full look is at all levels with the first pair of assumptions. Hard is looked at again with both switched.
SWITCHED = Assumptions(at_once=True, ungrouped=0)
ATTACKS = ("attack", "landing", "raids")


@dataclass(frozen=True)
class Found:
    name: str
    check: str
    where: str  # Level, and the assumption that was switched.
    seen: str


def look(name: str) -> tuple[list[Found], set[str]]:
    """Give what was found at fault, and the words of the script that the model left out."""
    him = opponent(name)
    if not any(part in him.settings for part in ATTACKS):
        return _calm(him, "standard", "he attacks nobody"), set()
    found: list[Found] = []
    unknown: set[str] = set()
    ways = [(level, Assumptions(), level) for level in LEVELS]
    ways.append(("hard", SWITCHED, "hard, a group counts at once and no mark reads 0"))
    attack = him.settings.get("attack", {})
    # His raids stop once the thing that he follows is taken. So they are judged while it is left alone.
    raids = "raids" in him.settings and "follows" in attack
    for level, assumed, where in ways:
        record = play(him, level, assumed, told=not raids)
        unknown |= record.unknown
        judged = judge(_without(him, "attack", raids), level, record)
        if assumed.ungrouped == 0:  # Then no number can spare anybody, and the guards leave on purpose (sentries.py).
            judged = [(check, seen) for check, seen in judged if check != "guards"]
        found += [Found(name, check, where, seen) for check, seen in judged]
    if raids:
        record = play(him, "hard", Assumptions())
        judged = judge(_without(him, "raids", True), "hard", record)
        found += [Found(name, check, "hard, taken", seen) for check, seen in judged]
    found += _from_nobody(him)
    if attack.get("after") in {"war", "town"} or "follows" in attack:
        found += _calm(him, "hard", "nothing has happened yet", part="wave")
    return found, unknown


def _without(him: Opponent, part: str, drop: bool) -> Opponent:
    return replace(him, settings={key: value for key, value in him.settings.items() if key != part}) if drop else him


def _from_nobody(him: Opponent) -> list[Found]:
    """Say when no wave ever leaves one who has no soldier yet and reads 0 for no mark, though one does otherwise."""
    if "attack" not in him.settings or "(train " not in him.text:
        return []
    bare = replace(him, men=[man for man in him.men if man[2] in {VILLAGER, 0}])
    if any(each.group == "wave" for each in play(bare, "hard", Assumptions(ungrouped=0)).left):
        return []
    if not any(each.group == "wave" for each in play(bare, "hard", Assumptions()).left):
        return []  # He sends nobody without his start soldiers, whatever a man reads.
    return [Found(him.name, "from nobody", "hard, no mark reads 0", "with no soldier at the start no wave ever leaves")]


def _calm(him: Opponent, level: str, why: str, part: str = "") -> list[Found]:
    """Say when somebody leaves although no trigger has said anything."""
    record = play(him, level, Assumptions(), told=False, end=TOLD if part == "" else 40 * 60)
    left = [each for each in record.left if not part or each.group == part]
    if not left:
        return []
    return [Found(him.name, "calm", level, f"{why}, and a {left[0].group} leaves at {left[0].second} s")]
