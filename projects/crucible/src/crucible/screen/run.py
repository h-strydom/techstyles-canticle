"""The Crucible as the screen asks for it: the page of the run of the open save, and its battle in the game."""

import secrets
import threading
from collections.abc import Callable
from dataclasses import replace
from typing import final

from crucible import melee_log
from crucible.civs.load import load
from crucible.give.later import own_units
from crucible.goals import GOALS
from crucible.maps.archetypes import ARCHETYPES
from crucible.melee import field_map, items
from crucible.melee.battle_of import CannotPlayError, battle_of
from crucible.melee.model import Chosen, Kind, Rolled
from crucible.melee.pay import Reward
from crucible.melee.pool import Modifier
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.progress import Result
from crucible.melee.roll import NothingToOfferError
from crucible.melee.save import Save
from crucible.melee.yours import Yours, castle_units, yours
from crucible.run import progress
from crucible.run.deal import DIFFICULTY
from crucible.run.lapsed import LapsedError
from crucible.run.model import Run
from crucible.run.picks import boons, offer_of
from crucible.run.rules import Rules
from crucible.run.themes import Theme
from crucible.run.titles import ANY_ART, titles
from crucible.run.wild import TRADE_IN
from crucible.screen import result, run_crown
from crucible.screen.board import Cards, art
from crucible.screen.corners import corners
from crucible.screen.melee import Melee
from crucible.screen.report_first import report_first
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


def _levels(found: Rolled) -> list[dict[str, Chosen]]:
    """Give for each enemy what lies on him: his curses, and what holds for everyone on the map."""
    return [{chosen.id: chosen for chosen in (*found.globals, *each.curses)} for each in found.enemies]


def _in_all(theme: Theme, run: Run) -> dict[str, int]:
    """Give the level that every enemy of every battle of the run has of each rule of its theme."""
    enemies = [each for battle in run.battles for each in _levels(battle)]
    return {key: min(each[key].level if key in each else 0 for each in enemies) for key in theme.holds}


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
        self._left: View | None = None  # what was said at an end without a winner
        self._written: tuple[Rolled, Yours] | None = None  # what the battle that is out was written with
        self._said = ""
        self._lock = threading.RLock()

    def _gives(self, boon: Modifier, mine: Yours) -> str:
        """Say what a wild boon gives. People's Guard names the resource of the unit that your Castle trains."""
        if all(each.do != "peoples_guard" for each in boon.effects):
            return boon.gives
        own = castle_units(mine) or own_units(self._catalogue, mine.civ)
        costs = self._catalogue.costs.get("things", {})
        found = [each for each in ("food", "wood", "stone") if set(own) & set(costs.get(each, []))]
        return f"No gold cost: your unique unit, the gold is added to its {' or '.join(found) or 'food'}"

    def _boon(self, chosen: Chosen, mine: Yours) -> RunBoon:
        boon, title = self._boons.get(chosen.id), titles().get(chosen.id)
        name, art_of = (title.title, title.art) if title else (chosen.name, ANY_ART)
        if boon is None or not boon.wild:  # a saved hand holds the words of its time: those of today are shown
            return RunBoon(name, boon.name if boon else chosen.name, "", wild=False, art=art_of)
        return RunBoon(name, self._gives(boon, mine), boon.costs, wild=True, art=art_of)

    def _theme(self, theme: Theme, levels: dict[str, int]) -> RunTheme:
        offered = {each.id: each for each in self._rules.pool.modifiers}
        held = [offered[key] for key in theme.holds if key in offered and levels[key]]
        always = tuple(
            RunModifier(
                each.name,
                self._cards.text(Chosen(each.id, each.name, levels[each.id], 0)),
                everyone=each.kind in _FOR_ALL,
            )
            for each in held
        )
        answers = tuple(each.text for each in theme.answers)
        return RunTheme(theme.name, _ART.get(theme.id, ""), theme.says, (*always, *_on_every_map(theme)), answers)

    def _curses(self, theme: Theme, run: Run, place: int) -> tuple[RunModifier, ...]:
        """Give what a battle has beyond what all five have, each level of it with whom it falls on."""
        enemies = _levels(run.battles[place])
        in_all = _in_all(theme, run)
        boss = 0 if place == len(run.battles) - 1 else None  # the first enemy of the last battle
        found: list[RunModifier] = []
        for key in dict.fromkeys(key for each in enemies for key in each):
            on: dict[int, list[int]] = {}  # the enemies by their level
            for number, each in enumerate(enemies):
                if key in each:
                    on.setdefault(each[key].level, []).append(number)
            for level, numbers in sorted(on.items()):
                if level <= in_all.get(key, 0):
                    continue
                chosen = enemies[numbers[0]][key]
                name, text = chosen.name, self._cards.text(chosen)
                if len(numbers) < len(enemies):
                    only_boss = numbers == [boss]
                    name = f"Boss: {name}" if only_boss else name
                    whom = theme.boss.name if only_boss else "the other enemies"
                    text = f"{text.removesuffix(': Enemies')}: {whom}"
                found.append(RunModifier(name, text, everyone=False))
        return tuple(found)

    def _battle(self, run: Run, theme: Theme, place: int, found: Rolled) -> RunBattle:
        board = self._cards.board(found)
        spec = field_map.spec(found)
        around = corners(GOALS[found.goal], ARCHETYPES[spec.archetype].dials, spec.dials)
        return RunBattle(
            numeral=NUMERALS[place],
            map=board.map,
            map_art=board.map_art,
            goal=board.goal.name,
            goal_text=board.goal.text,
            signs=tuple(RunSign(f"{corner.title}: {corner.name}", corner.art) for corner in around if corner.art),
            enemies=tuple(RunSign(seat.civ, seat.art) for seat in board.seats if not seat.ally),
            curses=self._curses(theme, run, place),
            boss=theme.boss.name if place == len(run.battles) - 1 else "",
            won=place < run.stage,
        )

    def _mine(self, save: Save) -> Yours:
        run = save.run
        return yours(run.mixing if run and run.started else save.mixing, self._rules.stock)

    def _brings_item(self, save: Save) -> bool:
        return any(items.can_improve(each, save.owned) for each in self._rules.items)

    def _without(self, save: Save, why: str) -> RunPage:
        civ = self._mine(save).civ
        names = tuple(each.title() for each in DIFFICULTIES)
        return RunPage(
            self._sample,
            why,
            None,
            (),
            0,
            civ,
            art(civ),
            names,
            0,
            True,
            (),
            (),
            (),
            "",
            "",
            0,
            "",
            "",
            len(save.prizes),
            self._brings_item(save),
        )

    def _shown(self) -> RunPage:
        save = self._table.kept()
        run = save.run
        if run is None:
            return self._without(save, self._said or f"No run is waiting. Every {self._wins()} wins open one.")
        theme = next(each for each in self._rules.themes if each.id == run.theme)
        mine = self._mine(save)
        civ = mine.civ
        battles = tuple(self._battle(run, theme, place, each) for place, each in enumerate(run.battles))
        left = len(run.battles) - 1 - run.stage + run.more
        offer = tuple(self._boon(each, mine) for each in run.cards)
        before = f"Battle {NUMERALS[run.stage - 1]} is won" if run.stage else f"Before battle {NUMERALS[0]}"
        title = f"{before}: pick a boon" if run.cards else ""
        traded = run.gone and run.picks and run.picks[-1].id == TRADE_IN  # on the pick that follows it only
        lost = f"Trade-In took {titles()[run.gone[-1]].title}. " if traded else ""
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
            theme=self._theme(theme, _in_all(theme, run)),
            battles=battles,
            stage=run.stage,
            civ=civ,
            civ_art=art(civ),
            difficulties=tuple(each.title() for each in DIFFICULTIES),
            difficulty=DIFFICULTIES.index(progress.next_difficulty(run)),
            fixed=run.started,
            held=tuple(self._boon(each, mine) for each in run.picks),
            slots=tuple(f"After {NUMERALS[place]}" for place in range(run.stage, len(run.battles) - 1))[: max(left, 0)],
            offer=offer,
            offer_title=title,
            offer_note=f"{lost}It stays with you until the run ends.{more}" if offer else "",
            offer_number=offer_of(run),
            note=told if run.stage == 0 else f"{run.stage} of {len(run.battles)} won",
            action="Start the run" if not run.started else f"Play battle {NUMERALS[run.stage]}",
            prizes=len(save.prizes),
            brings_item=self._brings_item(save),
            crown=run_crown.actions(save, self._rules, NUMERALS),
        )

    def _wins(self) -> int:
        return self._rules.prices.wins_for_a_run

    def page(self) -> RunPage:
        """Give the page, and roll the run that is due if none is open."""
        with self._lock:
            self._said = ""
            seed = secrets.randbelow(10**9 - 1) + 1

            def due(save: Save) -> Save:
                if save.run is None and save.runs > 0 and not save.prizes:
                    return progress.open_run(save, self._rules, seed)
                return progress.withdraw(save, self._rules)

            try:
                self._write(due)
            except NothingToOfferError:
                self._said = SHORT_OF_PROOF
            return self._shown()

    def _write(self, make: Callable[[Save], Save]) -> None:
        """Change the save. A roll takes seconds, so it is made first, without the lock of the table.

        What the player bought meanwhile is not undone: where the save is another by then, it is made again of that.
        """
        before = self._table.kept()
        made = make(before)
        _ = self._table.change(lambda now: made if now == before else make(now))

    def _change(self, change: Callable[[Save], Save]) -> RunPage:
        with self._lock:
            try:
                self._write(change)
            except ValueError as error:
                self._said = str(error)
            return self._shown()

    def difficulty(self, at: int) -> RunPage:
        """Set the difficulty of the whole run, by its place from the easiest, until it is started."""
        name = DIFFICULTIES[at] if 0 <= at < len(DIFFICULTIES) else DIFFICULTY
        return self._change(
            lambda save: progress.set_difficulty(save, progress.chosen_difficulty(save.run, name) if save.run else name)
        )

    def pick(self, offer: int, place: int) -> RunPage:
        """Take one of the boons that wait. A pick for another offer changes nothing."""

        def take(save: Save) -> Save:
            if save.run is None or offer != offer_of(save.run):
                return save
            return progress.pick(save, save.run.stage, place, self._rules)

        return self._change(take)

    def crown(self, action: str, choice: str) -> RunPage:
        """Use a Crown upgrade of the run on one of what the page offered."""
        return self._change(lambda save: run_crown.use(save, self._rules, action, choice))

    def claim(self, place: int) -> RunPage:
        """Take one of the items that wait at the end of a run. A run that is due after it is rolled at once."""
        with self._lock:
            _ = self._change(lambda save: progress.claim(save, place, self._rules))
            return self.page()

    def play(self) -> Match:
        """Take the next battle of the run into the game.

        A result that the player has not seen comes first. A battle that runs is not replaced, and neither is one that
        ended without a winner until the player has said what becomes of it. The one that waits is left as it is.
        """
        with self._lock:
            now = self.match()
            if self._end or now.state in ("playing", "void"):
                return now
            # Pressed again while the game loads it: a new mark would leave the match that loads without pay.
            if now.state == "waiting" and self._is_written():
                return replace(now, watch=True)
            return self._load()

    def again(self) -> Match:
        """Write the battle that ended without a winner anew."""
        with self._lock:
            now = self.match()
            if self._end or self._left is None:
                return now
            return self._load()

    def _is_written(self) -> bool:
        save = self._table.kept()
        if not (save.run and save.run.mark):
            return False
        try:
            found, mine, _ = progress.as_played(save, self._rules)
        except LapsedError:
            return False
        return self._written in (None, (found, mine))

    def _load(self) -> Match:
        before = self._table.kept()
        run_before = before.run.redone if before.run else ()
        try:
            started = progress.play(before, self._rules)
            if started.run is None:
                self._put(started)
                return self._refused("This run cannot be played any more. It stays due.")
            found, mine, _ = progress.as_played(started, self._rules)
            if not self._sample:
                battle = battle_of(found, self._rules.pool, started.run.mark, mine)
                if failed := self._table.session.play(battle=battle).error:
                    return self._refused(failed)
        except (ValueError, CannotPlayError, LapsedError) as error:
            return self._refused(str(error))
        self._pretended = None
        self._written = found, mine
        melee_log.going_out(started.run.mark, found, mine, self._table.path)
        self._put(started)
        waiting = result.waiting(found.difficulty, sample=self._sample)
        if started.run.redone == run_before:
            return waiting
        return replace(waiting, lines=(_anew(started.run), *waiting.lines))

    def _put(self, started: Save) -> None:
        """Keep what taking a battle of the run changes, and nothing else of the save that it started from."""
        _ = self._table.change(lambda now: replace(now, run=started.run, runs_started=started.runs_started))

    def _refused(self, why: str) -> Match:
        return Match("refused", self._sample, "Not now", (why,))

    def match(self) -> Match:
        """Say how the battle that is out stands. A result is paid the first time that it is seen."""
        with self._lock:
            run = self._table.kept().run
            self._left = None
            if self._end:
                return self._end
            if run is None or not run.mark:
                return Match("none", self._sample)
            difficulty = progress.next_difficulty(run)
            if self._sample:
                self._left = self._pretended
                return result.void(sample=True) if self._left else result.waiting(difficulty, sample=True)
            said, self._left = report_first(
                self._table.session,
                run.mark,
                difficulty,
                lambda view: self._settle(won=view.outcome == "won", said=view),
            )
            return said

    def _settle(self, *, won: bool, said: View) -> Match:
        run = self._table.kept().run
        assert run  # only a battle that is out has a result
        found = Result(run.mark, won, said.defeated, said.difficulty)
        counted: list[tuple[Save, Save, list[Reward]]] = []

        def count(save: Save) -> Save:
            after, rewards = progress.settle(save, found, self._rules)
            counted.append((save, after, rewards))
            return after

        self._write(count)
        before, after, rewards = counted[-1]
        melee_log.settled(run.mark, won, rewards, self._table.path)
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
        lines = (*lines, *result.feats_said(before, after))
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
            now = self.match()
            if self._end or self._left is None:
                return now
            return self._settle(won=False, said=self._left)

    def drop(self) -> Match:
        """Give up waiting for the battle that is out, when the game will never say how it ended."""
        with self._lock:
            now = self.match()  # the match may have ended since the last question
            if self._end or self._left:
                return now
            _ = self._table.change(progress.drop)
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
