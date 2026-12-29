"""The words about a battle that is out, and about its end."""

from collections.abc import Sequence

from crucible.melee.pay import Reward
from crucible.melee.prices import Prices
from crucible.melee.save import Save
from crucible.screen.values import Match, Paid, RewardKind, Wins
from crucible.session import View

KINDS: dict[str, RewardKind] = {"glory": "glory", "shards": "shard", "crowns": "crown", "item": "item"}


def wins(save: Save, prices: Prices, *, count: int | None = None) -> Wins:
    """Say how far the next Crucible run is. `count` shows other marks than the save holds."""
    left = prices.wins_for_a_run - save.wins
    said = f"{left} more {'win opens' if left == 1 else 'wins open'} a Crucible run"
    tip = f"Every {prices.wins_for_a_run} wins open one. Runs never expire."
    return Wins(save.wins if count is None else count, prices.wins_for_a_run, said, tip, save.runs)


def waiting(difficulty: str, *, sample: bool) -> Match:
    """Say what to do in the game."""
    how = "In the game, open Single Player, Scenario, pick canticle-crucible and start it."
    lines = (how, f"Set the difficulty there to {difficulty.title()}.", "The result comes back here by itself.")
    return Match("waiting", sample, "Waiting for the game", lines, watch=True)


def playing(second: int) -> Match:
    """Say that the game reports the battle."""
    lines = (f"Last report at game second {second}.", "The result comes back here by itself.")
    return Match("playing", sample=False, title="In battle", lines=lines, watch=True)


def unfinished(view: View, difficulty: str) -> Match:
    """Say what the game has said so far about a battle without a result."""
    if view.outcome == "playing":
        return playing(view.second)
    if view.outcome == "no winner":
        return void(sample=False)
    return waiting(difficulty, sample=False)  # no report yet, or no folder of a player to find one in


def void(*, sample: bool) -> Match:
    """Say that the match ended and nobody can be named."""
    lines = ("The match ended without a winner and a loser, so nothing counts.", "Your battle is still on the table.")
    return Match("void", sample, "No result", lines, watch=True)  # "Restart" in the game still counts


def ended(before: Save, after: Save, rewards: Sequence[Reward], prices: Prices, *, sample: bool) -> Match:
    """Say how a battle ended and exactly what was paid."""
    paid = tuple(Paid(KINDS[each.kind], each.amount, each.civ) for each in rewards)
    if after.won > before.won:
        opened = after.runs > before.runs
        marks = wins(after, prices, count=prices.wins_for_a_run if opened else None)
        lines = (f"A Crucible run is open. {after.runs} waiting." if opened else marks.words,)
        return Match("won", sample, "Victory", lines, paid, marks)
    if not sample:  # the report of the game does not say how far each enemy was broken (#4296)
        why = "A loss is not measured yet, so it pays nothing."
    elif paid:
        why = "Some Glory for how far you broke the enemy."
    else:
        why = "No Glory: too little of the enemy was broken."
    return Match("lost", sample, "Defeat", (why, "Your wins stay as they are."), paid)
