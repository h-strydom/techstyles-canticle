"""The words about a battle that is out, and about its end."""

from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, datetime

from crucible.achievements.held import due
from crucible.feats.pay import earned
from crucible.field import YOU
from crucible.melee import items, progress
from crucible.melee.model import Enemy
from crucible.melee.pay import Reward
from crucible.melee.prices import DIFFICULTIES, Prices
from crucible.melee.save import Save
from crucible.report_numbers import KILLER
from crucible.screen.board import art
from crucible.screen.values import Fallen, Levels, Match, Paid, RewardKind, Wins
from crucible.session import View

KINDS: dict[str, RewardKind] = {
    "glory": "glory",
    "shards": "shard",
    "region": "shard",
    "crowns": "crown",
    "item": "item",
}


def wins(save: Save, prices: Prices) -> Wins:
    """Say how far the next Crucible run is."""
    left = prices.wins_for_a_run - save.wins
    said = f"{left} more {'win opens' if left == 1 else 'wins open'} a Crucible run"
    tip = f"Every {prices.wins_for_a_run} wins open one. Runs never expire."
    opened = save.run is not None or save.runs > 0 or bool(save.prizes) or save.won >= prices.wins_for_a_run
    return Wins(save.wins, prices.wins_for_a_run, said, tip, save.runs, opened)


def levels(save: Save, prices: Prices) -> Levels:
    """Give Potential and Chaos as they are chosen, and say what each does and what opens more."""
    potential, chaos = progress.levels(save, prices)
    most = progress.chaos_max(save, prices)
    opens = ", ".join(f"{count} on {name.title()}" for name, count in prices.potential_opens.items() if count)
    return Levels(
        potential,
        save.potential_max,
        "Stronger enemies, a stronger ally and better rewards. "
        + f"A win at your highest, which is {save.potential_max}, opens more: {opens}.",
        chaos,
        most,
        "More can come for everyone and for you, and each computer player can turn out far stronger or weaker. "
        + f"Every {prices.chaos_every} Potential opens one, the next at {(most + 1) * prices.chaos_every}.",
    )


def counted(mark: int, won: bool, said: View) -> progress.Result:
    """Give what is counted of a battle: all that the game said of it, and when it was seen."""
    return progress.Result(
        mark,
        won,
        said.defeated,
        said.difficulty,
        played=datetime.now(UTC).isoformat(),
        report=said.version,
        length=said.second if said.second > 0 else None,
        players=said.players,
    )


def came(rewards: Sequence[Reward], *, sample: bool) -> Match:
    """Say which items came that a battle had paid before there was a list of items."""
    title = "Your item has come" if len(rewards) == 1 else "Your items have come"
    lines = ("Paid to you before there was a list of items.",)
    return Match("owed", sample, title, lines, paid=tuple(map(paid, rewards)))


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
_LOSS = "Or take it as a loss. Each enemy who had fallen still pays."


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


def _named(each: Reward) -> str:
    """Give the words behind the amount."""
    if each.item and each.item.id:
        return items.by_name(items.load())[each.item.id].name
    if each.kind == "glory":
        return "Glory"
    # "9 Teuton Shards": the name of each civilization that ends in s is the plural of its adjective.
    of = f"{each.civ.removesuffix('s')} " if each.civ else ""
    many = "Crowns" if each.kind == "crowns" else "Shards"
    return of + (many[:-1] if each.amount == 1 else many)


def paid(each: Reward) -> Paid:
    return Paid(KINDS[each.kind], each.amount, _named(each))


def _kings(before: Save, after: Save) -> tuple[str, ...]:
    """Say who took whose King. The players of a battle are you, then your ally, then the enemies."""
    fought, rolled = after.battles[-1], before.playing
    if rolled is None:
        return ()
    ally = (f"The {rolled.ally}",) if rolled.ally else ()
    names = ("You", *ally, *(f"The {each.civ}" for each in rolled.enemies))
    said: list[str] = []
    bonus = before.playing_as is not None and before.playing_as.king_draws > 0
    for owner, tally in zip(names, fought.players, strict=False):
        killer = tally.numbers.get(KILLER)
        of = f"the King of {owner.replace('The ', 'the ', 1)}"
        if killer:
            said.append(f"{names[killer - YOU]} took {of}.")
        elif killer == 0 and bonus:
            said.append(f"Nobody is named for {of}, so nobody got its bonus.")
    return tuple(said)


def feats_said(before: Save, after: Save) -> tuple[str, ...]:
    """Give each feat and achievement that this result reached a line of its own."""
    feats = (
        f"{each.feat.name}: {each.feat.says(each.need)}. {each.pay.amount} {_named(each.pay)} to claim under Feats."
        for each in earned(before, after)
    )
    was = due(before)
    return (*feats, *(f"{one.name}: {one.text}. Claim it under Feats." for one in due(after) if one not in was))


def split(enemies: Sequence[Enemy], rewards: Sequence[Reward]) -> tuple[tuple[Fallen, ...], tuple[Paid, ...]]:
    """Give what each fallen enemy paid, and what came on top of that."""
    fell = [(enemies[each.by].civ, each) for each in rewards if each.by is not None]
    fallen = tuple(Fallen(civ, art(civ), paid(each)) for civ, each in fell)
    return fallen, tuple(paid(each) for each in rewards if each.by is None)


def ended(  # noqa: PLR0913 what a result is told from, each named
    before: Save, after: Save, rewards: Sequence[Reward], marks: Wins | None, *, sample: bool, played: str = ""
) -> Match:
    """Say how a battle ended and exactly what was paid. `played` is the difficulty that the game named.

    `marks` say how far the next run is after it, and are none where nothing speaks of runs.
    """
    fallen, on_top = split(before.playing.enemies if before.playing else (), rewards)
    reached = feats_said(before, after)
    more = (*_kings(before, after), *reached)
    if after.won > before.won:
        if marks and after.runs > before.runs:
            said = f"A Crucible run is open. {after.runs} waiting."
            marks = replace(marks, count=marks.of, words=said)
        return Match("won", sample, "Victory", (*_easier(before, played), *more), fallen, on_top, marks)
    if fallen:
        lines = ("What you brought down is yours all the same.", *_easier(before, played))
    else:
        lines = ("No enemy fell." if reached else "No enemy fell, so nothing is paid.",)
    return Match("lost", sample, "Defeat", (*lines, *more), fallen, wins=marks)
