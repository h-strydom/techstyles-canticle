"""The words about a battle that is out, and about its end."""

from collections.abc import Sequence

from crucible.melee.pay import Reward
from crucible.melee.prices import DIFFICULTIES, Prices
from crucible.melee.save import Save
from crucible.screen.values import Match, Paid, RewardKind, Wins
from crucible.session import View

KINDS: dict[str, RewardKind] = {
    "glory": "glory",
    "shards": "shard",
    "region": "shard",
    "crowns": "crown",
    "item": "item",
}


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
    if view.outcome == "ally plays on":
        return ally_plays_on()
    return waiting(difficulty, sample=False)  # no report yet, or no folder of a player to find one in


_CHOICE = ("Load it again to play it as it was. A win then still counts.",)
_LOSS = "Or take it as a loss, which pays for how far you broke the enemy."


def void(*, sample: bool) -> Match:
    """Say that for you the match has ended, and the report does not say how."""
    lines = (
        "For you the match ended, and the game did not say clearly how. A quit, a resignation and a defeat can look "
        + "the same.",
        *_CHOICE,
        _LOSS,
    )
    return Match("void", sample, "No result", lines, watch=True)  # "Restart" in the game still counts


def ally_plays_on() -> Match:
    """Say that you are out, and the battle is not yet lost."""
    lines = ("You have nothing left, and your ally fights on. If your ally wins, you win.", *_CHOICE, _LOSS)
    return Match("void", sample=False, title="Your ally fights on", lines=lines, watch=True)


def _easier(before: Save, played: str) -> tuple[str, ...]:
    """Say why the pay is below the estimate, when the game was set easier than the card."""
    card = before.playing.difficulty if before.playing else ""
    if not (card and played) or DIFFICULTIES.index(played) >= DIFFICULTIES.index(card):
        return ()
    return (f"Played on {played.title()}, not {card.title()} as rolled, so it pays less.",)


def ended(  # noqa: PLR0913 what a result is told from, each named
    before: Save, after: Save, rewards: Sequence[Reward], prices: Prices, *, sample: bool, played: str = ""
) -> Match:
    """Say how a battle ended and exactly what was paid. `played` is the difficulty that the game named."""
    paid = tuple(
        Paid(KINDS[each.kind], each.amount, f"{each.civ} region" if each.kind == "region" else each.civ)
        for each in rewards
    )
    if after.won > before.won:
        opened = after.runs > before.runs
        marks = wins(after, prices, count=prices.wins_for_a_run if opened else None)
        lines = (f"A Crucible run is open. {after.runs} waiting." if opened else marks.words,)
        return Match("won", sample, "Victory", (*lines, *_easier(before, played)), paid, marks)
    why = "Some Glory for how far you broke the enemy." if paid else "No Glory: too little of the enemy was broken."
    lines = (why, "Your wins stay as they are.", *(_easier(before, played) if paid else ()))
    return Match("lost", sample, "Defeat", lines, paid)
