"""Everything a run is made from, and what is still missing for one."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from crucible.goals import CONQUER, GOALS
from crucible.melee.items import Item
from crucible.melee.model import Kind, Rolled
from crucible.melee.pool import Modifier, Opponent, Pool
from crucible.melee.prices import Prices
from crucible.melee.yours import Yours
from crucible.mixing.stock import Stock
from crucible.run.made import build as build_battle
from crucible.run.prices import RunPrices
from crucible.run.themes import Curse, Theme
from crucible.run.themes import load as load_themes


@dataclass(frozen=True)
class Rules:
    """The pool and the numbers of the Grand Melee, those of a run, the themes, and the pieces that can be given."""

    pool: Pool
    prices: Prices
    run: RunPrices
    stock: Stock | None = None  # without one no piece was seen
    themes: tuple[Theme, ...] = field(default_factory=load_themes)
    build: Callable[[Rolled, Pool, Yours], None] = build_battle  # it raises what `made.FAILURES` names
    items: tuple[Item, ...] = ()  # the items that can be offered


def known(pool: Pool) -> dict[str, Modifier]:
    """Give the offered modifiers by their names in the data."""
    return {each.id: each for each in pool.modifiers}


def seen_with(enemy: Opponent, curse: Curse) -> bool:
    """Say whether this enemy was seen with a curse or a Global, at this level or above."""
    proof = enemy.seen.get(curse.id)
    return curse.id in enemy.seen and (proof is None or proof.level >= curse.level)


def needed(theme: Theme, place: int) -> tuple[Curse, ...]:
    """Give what every enemy of one battle of a theme has: what holds, and what that battle adds."""
    added = theme.curses[place]
    own = {each.id for each in added}
    return (*(Curse(each) for each in theme.holds if each not in own), *added)


def enemies(rules: Rules, theme: Theme, place: int) -> list[Opponent]:
    """Give the enemies of a theme that were seen with all that a battle gives them."""
    wanted = needed(theme, place)
    return [each for each in rules.pool.opponents if each.civ in theme.civs and all(seen_with(each, c) for c in wanted)]


def can_lead(theme: Theme, enemy: Opponent) -> bool:
    """Say whether this enemy was seen with the boss's goal and curses."""
    return theme.boss.goal in enemy.seen and all(seen_with(enemy, each) for each in theme.boss.curses)


def _modifiers_short(rules: Rules, theme: Theme) -> list[str]:
    offered = known(rules.pool)
    wanted = [*(Curse(each) for each in theme.holds), *theme.boss.curses]
    wanted += [curse for battle in theme.curses for curse in battle]
    short = dict.fromkeys(
        each.id
        for each in wanted
        if each.id not in offered or (offered[each.id].levels and offered[each.id].levels < each.level)
    )
    return [f"Not seen in the game, or not at the level that it takes: {', '.join(short)}."] if short else []


def _enemies_short(rules: Rules, theme: Theme) -> list[str]:
    found: list[str] = []
    for place, rung in enumerate(rules.run.rungs):
        need, have = min(rung.players) - 1, len(enemies(rules, theme, place))
        if have < need:
            found.append(f"Battle {place + 1}: {need - have} of {need} enemy civilizations are missing.")
    last = [each for each in enemies(rules, theme, len(rules.run.rungs) - 1) if theme.boss.goal in each.seen]
    goal = theme.boss.goal
    offered = any(each.id == goal for each in rules.pool.goals) or goal == CONQUER.id
    enough = min(rules.run.rungs[-1].players) - 1
    if not offered or len(last) < enough or not any(can_lead(theme, each) for each in last):
        found.append(f"The boss is missing: no enemy of the theme was seen with {GOALS[goal].name} and his curses.")
    return found


def lacking(rules: Rules, theme: Theme) -> tuple[str, ...]:
    """Say what one theme still lacks, or nothing."""
    return (*_modifiers_short(rules, theme), *_enemies_short(rules, theme))


def _cards_short(rules: Rules) -> Sequence[str]:
    boons = sum(each.kind is Kind.BOON and not each.wild for each in rules.pool.modifiers)
    enough = rules.run.allowed({}, "boons_offered") + len(rules.run.rungs) - 2  # each pick uses up one
    return [f"{enough - boons} of {enough} Boons to pick from are missing."] if boons < enough else []


def missing(rules: Rules) -> tuple[str, ...]:
    """Say what a run still lacks, or nothing. Only what a match has shown counts (rules 6 and 9 of the plan).

    A run can be opened as soon as one theme is whole.
    """
    themes: list[str] = []
    if all(lacking(rules, each) for each in rules.themes):
        themes = [f"{each.name}: {' '.join(lacking(rules, each))}" for each in rules.themes]
    return (*themes, *_cards_short(rules))
