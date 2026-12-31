"""The four signs round the map: what each says about a roll, and which picture it shows."""

from collections.abc import Mapping

from crucible.goals import Goal
from crucible.maps.dials import Dial, Dials, filled
from crucible.screen.values import Corner

# Each corner: its title, the dials that it speaks for, and what it says when the roll has nothing for it.
CORNERS = (
    ("Layout", ("start", "ways"), "Open start"),
    ("Resources", ("mines", "food", "prey"), "Usual resources"),
    ("Landmark", ("middle", "ponds"), "No landmark"),
)
# The picture of a dial, or of one of its values. An open start is the plain case, and has none.
PICTURES: Mapping[str, str] = {
    "start=palisade": "palisade",
    "start=stone": "walls",
    "ways": "gate",
    "mines": "resources",
    "food": "resources",
    "prey": "resources",
    "middle=gold": "gold",
    "middle=wood": "wood",
    "middle=hunt": "meat",
    "ponds": "ponds",
}
# Where the words of a map card are too long to stand under a sign.
SHORT: Mapping[str, str] = {"middle=gold": "Gold pit", "middle=wood": "Wooded middle", "middle=hunt": "Game in middle"}


def _picture(dial: str, value: str) -> str:
    return PICTURES.get(f"{dial}={value}", PICTURES.get(dial, ""))


def _corner(title: str, said: list[tuple[str, str, str]], plain: str) -> Corner:
    """Make a corner from the words and pictures of its dials."""
    if not said:
        return Corner(title, plain, "", (plain,), "")
    words = tuple(word for word, _, _ in said)
    more = f"and {len(words) - 1} more" if len(words) > 1 else ""
    return Corner(title, said[0][2], more, words, said[0][1])


def corners(goal: Goal, dials: tuple[Dial, ...], chosen: Dials) -> tuple[Corner, ...]:
    """Give the four corners of a roll: goal, layout, resources and landmark."""
    values = filled(dials, chosen)
    known = {dial.name: dial for dial in dials}
    found = [Corner("Goal", goal.name, "", (goal.text,), goal.art)]
    for title, names, plain in CORNERS:
        said = [
            (
                known[name].choices[values[name]],
                _picture(name, values[name]),
                SHORT.get(f"{name}={values[name]}", known[name].choices[values[name]]),
            )
            for name in names
            if name in known and known[name].choices[values[name]] and _picture(name, values[name])
        ]
        found.append(_corner(title, said, plain))
    return tuple(found)
