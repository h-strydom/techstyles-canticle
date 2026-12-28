"""When Lower Egypt has its 2000 food, by arithmetic: its economy and attacks second by second, as its script orders.

A villager brings 19 food a minute from a Farm and 18 wood, a Farm eats 75 wood for each 250 food, and a soldier takes
26 seconds. Beside the town three may work at once at two berry bushes and fish on the shore, which hold 600 food. All
of it is our assumption, and nobody has measured it.
"""

from dataclasses import dataclass, field

from ror_missions.opponents import FIRST_VILLAGERS
from ror_missions.settings import SAVING_STEPS, Settings, numbers

FOOD, WOOD, FARM_WOOD_A_FOOD = 19 / 60, 18 / 60, 75 / 250
VILLAGER, SOLDIER, FARM, MARKET = 50, 50, 75, 150  # Food, food, wood, wood.
VILLAGER_SECONDS, SOLDIER_SECONDS, BUILD_SECONDS, WALK = 25, 26, 40, 30
BY_HAND, THERE = 3, 600.0  # Who works at what grows beside the town, and the food that lies there.


@dataclass
class _Town:
    found: dict[str, int]
    gather: list[int]
    amount: float  # The food of his goal.
    food: float
    wood: float
    villagers: list[int]  # Since which second each is there.
    farms: int
    markets: int
    soldiers: int
    size: int  # Of the next wave.
    wave_at: int
    lies: float = THERE
    second: int = 0
    saving: bool = False
    villager_at: int = 0
    soldier_at: int = 0
    building: list[tuple[int, str]] = field(default_factory=list[tuple[int, str]])

    def finish(self) -> None:
        if self.villager_at == self.second:
            self.villagers.append(self.second)
            self.villager_at = 0
        if self.soldier_at == self.second:
            self.soldiers += 1
            self.soldier_at = 0
        for done in [each for each in self.building if each[0] <= self.second]:
            self.building.remove(done)
            self.farms += done[1] == "farm"
            self.markets += done[1] == "market"

    def keep(self) -> None:
        """Say whether he saves: an eighth of the food of his goal more with each step of time."""
        start, step = self.found["gl-keeps-from"], self.found["gl-keeps-step"]
        self.saving = len(self.villagers) >= FIRST_VILLAGERS and any(
            self.second >= start + part * step and self.food < self.amount * (part + 1) // SAVING_STEPS
            for part in range(SAVING_STEPS)
        )

    def train(self) -> None:
        wanted = self.found["gl-villagers-wanted"]
        if not (self.villager_at or self.saving) and len(self.villagers) < wanted and self.food >= VILLAGER:
            self.food -= VILLAGER
            self.villager_at = self.second + VILLAGER_SECONDS
        army = self.size if self.saving else self.found["gl-wanted-1"]
        if not self.soldier_at and len(self.villagers) >= 6 and self.soldiers < army and self.food >= SOLDIER:
            self.food -= SOLDIER
            self.soldier_at = self.second + SOLDIER_SECONDS

    def build(self) -> None:
        kinds = [kind for _, kind in self.building]
        if not self.markets and "market" not in kinds and self.wood >= MARKET:
            self.wood -= MARKET
            self.building.append((self.second + BUILD_SECONDS, "market"))
        enough = len(self.villagers) >= min(8, self.found["gl-villagers-wanted"])
        short = self.farms + kinds.count("farm") < self.found["gl-farms-wanted"] and kinds.count("farm") < 2
        if self.markets and enough and short and self.wood >= FARM:
            self.wood -= FARM
            self.building.append((self.second + BUILD_SECONDS, "farm"))

    def attack(self) -> None:
        if self.second >= self.wave_at and self.soldiers >= self.size:
            self.soldiers -= self.size
            self.size = min(self.size + 1, self.found["gl-largest"])
            self.wave_at = self.second + self.found["gl-pause"]

    def gather_in(self) -> None:
        working = sum(self.second - since >= WALK for since in self.villagers)
        nearly = self.food >= self.amount * (SAVING_STEPS - 1) // SAVING_STEPS
        share = [0, 100] if nearly and self.second < self.found["gl-keeps-end"] else self.gather
        on_food = working * share[0] / 100
        farmed = min(on_food, self.farms) * FOOD
        picked = min(self.lies, max(0.0, min(on_food - self.farms, BY_HAND)) * FOOD)
        self.lies -= picked
        self.food += farmed + picked
        self.wood = max(0.0, self.wood + working * share[1] / 100 * WOOD - farmed * FARM_WOOD_A_FOOD)


def minute_of_the_food(his: Settings, level: str, start: dict[str, int]) -> float:
    """Give the minute in which he has his food, from what stands and is in store at the start."""
    found, town = numbers(level, his), his.get("town", {})
    model = _Town(
        found,
        town.get("gather", [100, 0]),
        town.get("keeps_food", [0.0])[0],
        start["food"],
        start["wood"],
        [-WALK] * start["villagers"],
        start["farms"],
        start["markets"],
        start["soldiers"],
        found["gl-wave-size"],
        found["gl-first"],
    )
    while model.food < model.amount and model.second < 7200:
        model.second += 1
        model.finish()
        model.keep()
        model.train()
        model.build()
        model.attack()
        model.gather_in()
    return model.second / 60
