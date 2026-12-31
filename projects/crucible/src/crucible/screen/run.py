"""The Crucible as the screen asks for it: the page of the run of the open save, and its battle in the game."""

import secrets
import threading
from collections.abc import Callable
from dataclasses import replace
from typing import final

from crucible.civs.load import load
from crucible.give.later import own_units
from crucible.maps.archetypes import ARCHETYPES
from crucible.melee.battle_of import CannotPlayError, battle_of
from crucible.melee.model import Chosen, Kind, Rolled
from crucible.melee.pool import Modifier
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.progress import Result
from crucible.melee.roll import NothingToOfferError
from crucible.melee.save import Save
from crucible.melee.yours import yours
from crucible.run import progress
from crucible.run.deal import DIFFICULTY
from crucible.run.lapsed import LapsedError
from crucible.run.model import Run
from crucible.run.picks import boons
from crucible.run.rules import Rules
from crucible.run.themes import Theme
from crucible.run.titles import ANY_ART, titles
from crucible.screen import result
from crucible.screen.board import Cards, art
from crucible.screen.melee import Melee
from crucible.screen.run_values import RunBattle, RunBoon, RunModifier, RunPage, RunSign, RunTheme
from crucible.screen.values import Match, Pretended
from crucible.session import View

NUMERALS = ("I", "II", "III", "IV", "V")
_FOR_ALL = (Kind.GLOBAL,)
SHORT_OF_PROOF = "Too little has been seen in the game to fill a run yet. Your run stays due."
# The picture of each theme, from those of the game that are in the repository.
_ART = {
    "horde": "boons/champion",
    "iron_riders": "boons/paladin",
    "rain_of_arrows": "boons/arbalester",
    "walls_of_stone": "boons/stone_wall",
    "lean_years": "boons/mining_camp",
}


def _anew(run: Run) -> str:
    """Say which of the battles that are left are not the ones that were shown first."""
    changed = [NUMERALS[place] for place in run.redone if place >= run.stage]
    if not changed:
        return ""
    named = f"Battle {changed[0]}" if len(changed) == 1 else f"Battles {' and '.join(changed)}"
    was = "was" if len(changed) == 1 else "were"
    return f"{named} could not be made as shown, and {was} rolled anew."


def _on_every_map(theme: Theme) -> list[RunModifier]:
    """Give what the theme sets on every map there is. A dial that only one map has holds nowhere else."""
    dials = [{dial.name: dial for dial in each.dials} for each in ARCHETYPES.values()]
    found: list[RunModifier] = []
    for name, values in theme.dials.items():
        if all(name in each for each in dials):
            said = " or ".join(dials[0][name].choices[value] for value in values)
            if name == "start" and "open" not in values:  # which kind of wall is the map's own matter
                said = "Every town starts walled"
            found.append(RunModifier(said, "On every map of this run", everyone=True))
    return found


@final
class RunTable:
    """One player before his run. It shares the save and the wait for the game with his Grand Melee."""

    def __init__(self, table: Melee, rules: Rules, *, sample: bool = False) -> None:
        self._table, self._rules, self._sample = table, rules, sample
        self._cards = Cards(rules.pool, rules.prices)
        self._catalogue = load()
        self._boons = {each.id: each for each in boons(rules)}
        self._end: Match | None = None
        self._pretended: View | None = None  # a made-up end without a winner
        self._said = ""
        self._lock = threading.RLock()

    def _gives(self, boon: Modifier, civ: str) -> str:
        """Say what a wild boon gives. People's Guard names the resource of the unit of the civilization at hand."""
        if all(each.do != "peoples_guard" for each in boon.effects):
            return boon.gives
        own = own_units(self._catalogue, civ)
        costs = self._catalogue.costs.get("things", {})
        found = [each for each in ("food", "wood", "stone") if set(own) & set(costs.get(each, []))]
        return f"No gold cost: your unique unit, the gold is added to its {' or '.join(found) or 'food'}"

    def _boon(self, chosen: Chosen, civ: str) -> RunBoon:
        boon, title = self._boons.get(chosen.id), titles().get(chosen.id)
        name, art_of = (title.title, title.art) if title else (chosen.name, ANY_ART)
        if boon is None or not boon.wild:  # a saved hand holds the words of its time: those of today are shown
            return RunBoon(name, boon.name if boon else chosen.name, "", wild=False, art=art_of)
        return RunBoon(name, self._gives(boon, civ), boon.costs, wild=True, art=art_of)

    def _theme(self, theme: Theme) -> RunTheme:
        offered = {each.id: each for each in self._rules.pool.modifiers}
        held = [offered[key] for key in theme.holds if key in offered]
        always = tuple(
            RunModifier(each.name, self._cards.text(Chosen(each.id, each.name, 1, 0)), everyone=each.kind in _FOR_ALL)
            for each in held
        )
        answers = tuple(each.text for each in theme.answers)
        return RunTheme(theme.name, _ART.get(theme.id, ""), theme.says, (*always, *_on_every_map(theme)), answers)

    def _battle(self, run: Run, theme: Theme, place: int, found: Rolled) -> RunBattle:
        board = self._cards.board(found)
        held = {each.name for each in self._theme(theme).always}
        curses = {
            each.name: RunModifier(each.name, each.text, everyone=False)
            for each in (*board.globals, *(curse for seat in board.seats for curse in seat.curses))
            if each.name not in held
        }
        return RunBattle(
            numeral=NUMERALS[place],
            map=board.map,
            map_art=board.map_art,
            goal=board.goal.name,
            goal_text=board.goal.text,
            signs=tuple(
                RunSign(f"{corner.title}: {corner.name}", corner.art) for corner in board.corners if corner.art
            ),
            enemies=tuple(RunSign(seat.civ, seat.art) for seat in board.seats if not seat.ally),
            curses=tuple(curses.values()),
            boss=theme.boss.name if place == len(run.battles) - 1 else "",
            won=place < run.stage,
        )

    def _civ(self, save: Save) -> str:
        run = save.run
        return yours(run.mixing if run and run.started else save.mixing, self._rules.stock).civ

    def _without(self, save: Save, why: str) -> RunPage:
        civ = self._civ(save)
        names = tuple(each.title() for each in DIFFICULTIES)
        return RunPage(
            self._sample, why, None, (), 0, civ, art(civ), names, 0, True, (), (), (), "", "", "", "", len(save.prizes)
        )

    def _shown(self) -> RunPage:
        save = self._table.kept()
        run = save.run
        if run is None:
            return self._without(save, self._said or f"No run is waiting. Every {self._wins()} wins open one.")
        theme = next(each for each in self._rules.themes if each.id == run.theme)
        civ = self._civ(save)
        battles = tuple(self._battle(run, theme, place, each) for place, each in enumerate(run.battles))
        left = len(run.battles) - 1 - run.stage + run.more
        offer = tuple(self._boon(each, civ) for each in run.cards)
        title = f"Battle {NUMERALS[run.stage - 1]} is won: pick a boon" if run.cards else ""
        lost = f"Trade-In took {titles()[run.gone[-1]].title}. " if run.gone else ""
        more = f" {run.more} more to pick after this." if run.more else ""
        lives = self._rules.run.allowed(run.upgrades, "lives") - run.lost
        told = (
            "One lost battle ends the run. What you won stays."
            if not lives
            else f"{lives} {'life' if lives == 1 else 'lives'} to lose."
        )
        return RunPage(
            sample=self._sample,
            said=" ".join(filter(None, (self._said, _anew(run)))),
            theme=self._theme(theme),
            battles=battles,
            stage=run.stage,
            civ=civ,
            civ_art=art(civ),
            difficulties=tuple(each.title() for each in DIFFICULTIES),
            difficulty=DIFFICULTIES.index(run.battles[run.stage].difficulty),
            fixed=run.started,
            held=tuple(self._boon(each, civ) for each in run.picks),
            slots=tuple(f"After {NUMERALS[place]}" for place in range(run.stage, len(run.battles) - 1))[: max(left, 0)],
            offer=offer,
            offer_title=title,
            offer_note=f"{lost}It stays with you until the run ends.{more}" if offer else "",
            note=told if run.stage == 0 else f"{run.stage} of {len(run.battles)} won",
            action="Start the run" if not run.started else f"Play battle {NUMERALS[run.stage]}",
            prizes=len(save.prizes),
        )

    def _wins(self) -> int:
        return self._rules.prices.wins_for_a_run

    def page(self) -> RunPage:
        """Give the page, and roll the run that is due if none is open."""
        with self._lock:
            save = self._table.kept()
            self._said = ""
            if save.run is None and save.runs > 0 and not save.prizes:
                try:
                    opened = progress.open_run(save, self._rules, secrets.randbelow(10**9 - 1) + 1)
                    self._table.keep(opened)
                except NothingToOfferError:
                    self._said = SHORT_OF_PROOF
            else:
                self._table.keep(progress.withdraw(save, self._rules))
            return self._shown()

    def _change(self, change: Callable[[Save], Save]) -> RunPage:
        with self._lock:
            try:
                self._table.keep(change(self._table.kept()))
            except ValueError as error:
                self._said = str(error)
            return self._shown()

    def difficulty(self, at: int) -> RunPage:
        """Set the difficulty of the whole run, by its place from the easiest, until it is started."""
        name = DIFFICULTIES[at] if 0 <= at < len(DIFFICULTIES) else DIFFICULTY
        return self._change(lambda save: progress.set_difficulty(save, name))

    def pick(self, stage: int, place: int) -> RunPage:
        """Take one of the boons that wait."""
        return self._change(lambda save: progress.pick(save, stage, place, self._rules))

    def claim(self, place: int) -> RunPage:
        """Take one of the items that wait at the end of a run."""
        return self._change(lambda save: progress.claim(save, place, self._rules))

    def play(self) -> Match:
        """Take the next battle of the run into the game, or the same one once more."""
        with self._lock:
            if self._end:
                return self._end
            before = self._table.kept().run
            run_before = before.redone if before else ()
            try:
                started = progress.play(self._table.kept(), self._rules)
                if started.run is None:
                    self._table.keep(started)
                    return self._refused("This run cannot be played any more. It stays due.")
                found, mine, _ = progress.as_played(started, self._rules)
                if not self._sample:
                    battle = battle_of(found, self._rules.pool, started.run.mark, mine)
                    if failed := self._table.session.play(battle=battle).error:
                        return self._refused(failed)
            except (ValueError, CannotPlayError, LapsedError) as error:
                return self._refused(str(error))
            self._pretended = None
            self._table.keep(started)
            waiting = result.waiting(found.difficulty, sample=self._sample)
            if started.run.redone == run_before:
                return waiting
            return replace(waiting, lines=(_anew(started.run), *waiting.lines))

    def _refused(self, why: str) -> Match:
        return Match("refused", self._sample, "Not now", (why,))

    def match(self) -> Match:
        """Say how the battle that is out stands. A result is paid the first time that it is seen."""
        with self._lock:
            run = self._table.kept().run
            if self._end:
                return self._end
            if run is None or not run.mark:
                return Match("none", self._sample)
            difficulty = run.battles[run.stage].difficulty
            if self._sample:
                return result.void(sample=True) if self._pretended else result.waiting(difficulty, sample=True)
            self._table.session.watch(run.mark)  # after a new start of the app
            view = self._table.session.view()
            if view.outcome in ("won", "lost"):
                return self._settle(won=view.outcome == "won", said=view)
            return result.unfinished(view, difficulty)

    def _settle(self, *, won: bool, said: View) -> Match:
        before = self._table.kept()
        run = before.run
        assert run  # only a battle that is out has a result
        found = Result(run.mark, won, said.defeated, said.difficulty)
        after, rewards = progress.settle(before, found, self._rules)
        self._table.keep(after)
        fallen, on_top = result.split(run.battles[run.stage].enemies, rewards)
        if after.run is None:
            title = "The run is won" if won else "The run is lost"
        elif won:
            title = f"Battle {NUMERALS[run.stage]} is won"
        else:
            title = f"Battle {NUMERALS[run.stage]} is lost"
        if after.run is None:
            lines = ("The run is over. What you won stays.",)
        else:
            lines = () if won else ("You have a life left, so the run goes on.",)
        self._end = Match("won" if won else "lost", self._sample, title, lines, fallen, on_top)
        return self._end

    def seen(self) -> Match:
        """Let go of a result that the player has seen."""
        with self._lock:
            self._end = None
            return self.match()

    def take_loss(self) -> Match:
        """Count the battle that ended without a winner as lost."""
        with self._lock:
            run = self._table.kept().run
            if self._end or run is None or not run.mark:
                return self.match()
            view = self._pretended if self._sample else self._table.session.view()
            return self._settle(won=False, said=view or View("lost"))

    def drop(self) -> Match:
        """Give up waiting for the battle that is out."""
        with self._lock:
            if not self._end:
                self._table.keep(progress.drop(self._table.kept()))
                self._table.session.forget()
            return self.match()

    def pretend(self, outcome: Pretended) -> Match:
        """Put a made-up result in the place of the game's. Only with sample data."""
        with self._lock:
            run = self._table.kept().run
            if not self._sample or run is None or not run.mark:
                return self.match()
            if outcome == "no result":
                self._pretended = View("no winner")
                return self.match()
            return self._settle(won=outcome == "won", said=View(outcome))
