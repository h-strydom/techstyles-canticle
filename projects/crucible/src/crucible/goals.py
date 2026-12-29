"""What wins a battle. The card and the objective in the game say the same words."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Goal:
    """One goal. `art` names its sign."""

    id: str
    name: str
    text: str
    art: str


CONQUER = Goal("conquer", "Conquer", "Defeat every enemy", "conquest")
KING = Goal("king", "Kill the King", "Kill every enemy King", "regicide")
RAZE = Goal("raze", "Raze", "Raze every enemy Town Center", "sudden_death")
GOALS = {each.id: each for each in (CONQUER, KING, RAZE)}
