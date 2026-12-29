"""Names directions as the player sees them: the corner of the map at the top of the screen is north (seen in 775).

The corner (width, 0) is at the top, so x leads north-east and y leads south-east.
"""

import math

type Place = tuple[float, float]

_WORDS = ("east", "north-east", "north", "north-west", "west", "south-west", "south", "south-east")


def compass(here: Place, there: Place) -> str:
    """Give the direction in which `there` lies, seen from `here`, as one of eight words."""
    x, y = there[0] - here[0], there[1] - here[1]
    turns = math.atan2(x - y, x + y) / math.tau
    return _WORDS[round(turns * len(_WORDS)) % len(_WORDS)]
