"""The dials of a map: named values with fixed choices, each with the words that a card shows."""

import random
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Dial:
    """One dial. `choices` maps each value to the words of the card; an empty text means that it says nothing."""

    name: str
    choices: Mapping[str, str]
    usual: str
    weights: tuple[int, ...] = ()  # how often a roll picks each choice; empty means all alike


START = Dial("start", {"open": "Open start", "palisade": "Palisade start", "stone": "Arena walls"}, "open", (6, 2, 2))
MINES = Dial("mines", {"few": "Few mines", "usual": "", "rich": "Rich mines"}, "usual", (1, 3, 1))
FOOD = Dial(
    "food",
    {"little": "Little food", "usual": "", "plenty": "Plenty of food", "hunting": "Rich hunting"},
    "usual",
    (2, 5, 1, 2),
)
PREY = Dial("prey", {"usual": "", "boar": "Many boar", "bushes": "Berry bushes"}, "usual", (3, 1, 1))
PONDS = Dial(
    "ponds",
    {
        "none": "",
        "ponds": "Ponds with a few small fish",
        "many": "Ponds with a lot of fish",
        "booming": "Ponds booming with fish",
    },
    "none",
    (6, 2, 1, 1),
)
RELICS = Dial("relics", {"low": "Low Relics", "normal": "", "high": "High Relics"}, "normal", (1, 3, 1))
WAYS = Dial("ways", {"1": "One way in", "2": "Two ways in", "3": "Three ways in"}, "1")
MIDDLE = Dial(
    "middle",
    {"gold": "Gold in the middle", "wood": "Wood in the middle", "hunt": "Animals in the middle"},
    "gold",
)

Dials = Mapping[str, str]


def filled(dials: tuple[Dial, ...], chosen: Dials) -> dict[str, str]:
    """Return a value for each dial, the usual one where nothing is chosen.

    Raises:
        ValueError: a dial that this map does not have, or a value outside its choices.
    """
    known = {dial.name: dial for dial in dials}
    for name, value in chosen.items():
        if name not in known or value not in known[name].choices:
            raise ValueError(f"This map has no dial {name} with the value {value}.")
    return {name: chosen.get(name, dial.usual) for name, dial in known.items()}


def rolled(dials: tuple[Dial, ...], rng: random.Random) -> dict[str, str]:
    """Pick a value for each dial."""
    return {d.name: rng.choices(list(d.choices), d.weights or None)[0] for d in dials}


def words(dials: tuple[Dial, ...], chosen: Dials) -> tuple[str, ...]:
    """Return what the card says about the dials. A dial with nothing worth saying is left out."""
    values = filled(dials, chosen)
    return tuple(dial.choices[values[dial.name]] for dial in dials if dial.choices[values[dial.name]])
