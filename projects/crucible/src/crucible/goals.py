"""What wins a battle. The card and the objective in the game say the same words."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Goal:
    """One goal. `art` names its sign."""

    id: str
    name: str
    text: str
    art: str


CONQUER = Goal("conquer", "Conquest", "Defeat every enemy", "conquest")
KING = Goal("king", "Regicide", "Kill every enemy King, and keep yours alive", "regicide")
RAZE = Goal("raze", "Raze", "Raze every enemy Town Center", "sudden_death")
GOALS = {each.id: each for each in (CONQUER, KING, RAZE)}
