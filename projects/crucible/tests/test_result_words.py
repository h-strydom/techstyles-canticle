"""What the result of a battle says besides its pay: who took whose King, and the feats that were reached."""

from dataclasses import replace

from melee_battles import PRICES, battle

from crucible.melee import progress
from crucible.melee.fought import Taken
from crucible.melee.model import Enemy, Rolled, Side
from crucible.melee.save import Save
from crucible.report import Tally
from crucible.screen.result import ended
from crucible.screen.values import Match

ENEMIES = (Enemy("Franks"), Enemy("Goths"), Enemy("Mongols"))
FFA = replace(battle(side=Side.APART), enemies=ENEMIES, goal="king")


def told(
    rolled: Rolled = FFA,
    killed_by: tuple[int, ...] = (),
    *,
    won: bool = False,
    hours: int = 0,
) -> Match:
    """Give what is said of a battle with these killers of the Kings, which lasted so many hours."""
    before = replace(progress.start(replace(Save(), current=rolled)), playing_as=Taken("Franks"))
    players = (Tally(), *(Tally({"king_killed_by": by}) for by in killed_by))
    result = progress.Result(before.mark, won, (False,) * len(rolled.enemies), players=players, length=hours * 3600)
    after, rewards = progress.settle(before, result, PRICES)
    return ended(before, after, rewards, None, sample=False)


def test_the_result_says_who_took_whose_king() -> None:
    franks, goths = [line for line in told(killed_by=(1, 4, 0)).lines if " King of " in line]
    assert franks.index("You") < franks.index("Franks")
    assert goths.index("Mongols") < goths.index("Goths")


def test_each_feat_that_was_reached_has_a_line_with_its_pay() -> None:
    lines = told(won=True, hours=10).lines
    (veteran,) = [line for line in lines if "Veteran" in line]
    (franks,) = [line for line in lines if "Frank Shard" in line]
    assert "Glory" in veteran
    assert franks != veteran


def test_that_nothing_is_paid_is_not_said_when_a_feat_paid() -> None:
    assert any("nothing is paid" in line for line in told().lines)
    lines = told(hours=10).lines
    assert not any("nothing is paid" in line for line in lines)
    assert any("Veteran" in line for line in lines)
