"""The Grand Melee as the screen asks for it. It holds the save, and writes it after each change."""

import threading
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import final

import logbook
from crucible import melee_log
from crucible.achievements.held import due
from crucible.civs.origins import origins
from crucible.feats.pay import waiting
from crucible.melee import crown, field_map, glory, items, progress, save_file
from crucible.melee.battle_of import CannotPlayError, battle_of
from crucible.melee.entries import ALL, FEATS, entries
from crucible.melee.fought import Taken, Worn
from crucible.melee.items import Item
from crucible.melee.model import Rolled, Setup
from crucible.melee.owed import came, draw_owed
from crucible.melee.pool import Pool
from crucible.melee.prices import DIFFICULTIES, Prices
from crucible.melee.recalculate import recalculated
from crucible.melee.roll import NothingToOfferError
from crucible.melee.save import Save
from crucible.melee.unlock import RefusedError, unlock
from crucible.melee.yours import Yours, castle_unit, yours
from crucible.mixing.have import have, play_as
from crucible.mixing.stock import Stock
from crucible.screen import history, items_page, result, store
from crucible.screen.ahead import Ahead, Draw, draw_seed
from crucible.screen.board import Cards, art
from crucible.screen.report_first import report_first
from crucible.screen.values import CrownShop, Entry, Glory, History, ItemsPage, Match, Own, Pretended, Screen, Shop
from crucible.session import Session, View

FIRST_DIFFICULTY = "moderate"


@final
class Melee:
    """One player at the table. With `sample`, the game is left out and a made-up result takes its place."""

    def __init__(  # noqa: PLR0913 what it is made of, each named
        self,
        session: Session,
        pool: Pool,
        prices: Prices,
        path: Path,
        *,
        sample: bool = False,
        draw: Draw = draw_seed,
        stock: Stock | None = None,  # what of mixing was seen
        items: tuple[Item, ...] = (),  # those that can be drawn and worn,
        runs: bool = False,  # whether a run can be filled from what was seen
        version: str = "",  # of the program; without one it never offers to recalculate
    ) -> None:
        self._session, self._pool, self._prices, self._path = session, pool, prices, path
        self._sample, self._stock, self._items = sample, stock, items
        self._version = version
        self._runs = runs  # without it nothing speaks of runs
        loaded = save_file.read(path)
        self._save, self._notice = loaded.save or Save(), loaded.said
        melee_log.opened(path, self._save, self._notice)
        self._unwritten = ""  # why the last write failed
        self._writable = loaded.save is not None
        shown = self._save.current or self._save.previous
        self._difficulty = shown.difficulty if shown else FIRST_DIFFICULTY
        self._cards = Cards(pool, prices)
        self._ahead = Ahead(pool, prices, draw)
        self._empty = ""
        self._end: Match | None = None  # a result that the player has not seen yet
        self._came: Match | None = None  # owed items that were drawn, until the player has seen which
        self._written: Yours | None = None  # what the battle that is out was written with, as far as we know
        self._left: View | None = None  # what the game said at an end without a winner
        self._pretended_left: View | None = None  # the same, made up
        self._lock = threading.Lock()  # the window calls from a thread of its own for each call
        if pool.opponents:
            self._ahead.prepare(self._save.potential_max)

    @property
    def sample(self) -> bool:
        """Whether this is made-up data, of which nothing goes to the game."""
        return self._sample

    @property
    def stock(self) -> Stock | None:
        """What can be given of the pieces."""
        return self._stock

    def change(self, make: Callable[[Save], Save]) -> tuple[Save, str]:
        """Change the save, for another screen of the same player. Give it, and what he has to be told."""
        with self._lock:
            made = make(self._save)
            if made != self._save:
                self._keep(made)
            return self._save, self._unwritten or self._notice

    def _mine(self) -> Yours:
        return yours(self._save.mixing, self._stock)

    def _battle_mine(self) -> Yours:
        """Give what of yours goes into a battle now."""
        worn = items.effects_of(items.load(), self._worn())
        return crown.with_crowns(glory.with_upgrades(self._mine(), self._save, worn), self._save)

    def _usable(self) -> crown.Usable:
        return crown.Usable(self._stock, self._items)

    def _keep(self, save: Save) -> None:
        melee_log.changed(self._save, save)
        self._save = save
        if not self._writable:
            return
        try:
            save_file.write(save, self._path)
        except OSError as error:
            logbook.failure("save not written", error, file=self._path)
            self._unwritten = f"Your save could not be written: {error}"
        else:
            self._unwritten = ""

    @property
    def path(self) -> Path:
        """The file of the open save."""
        return self._path

    @property
    def session(self) -> Session:
        """The one wait for the game of this save."""
        return self._session

    def keep(self, save: Save) -> None:
        """Hold and write the save as a Crucible run changed it."""
        with self._lock:
            self._keep(save)

    def kept(self) -> Save:
        """Give the save as it is now."""
        return self._save

    def draw_owed(self) -> None:
        """Draw the items that are owed, when the player opens the save, and keep what has to be said of them."""
        with self._lock:
            # Made-up data offers the whole list, which must not decide what a real save owns.
            drawn = self._save if self._sample else draw_owed(self._save, self._items)
            if drawn == self._save:
                return
            self._came = result.came(came(self._save, drawn), sample=self._sample)
            self._keep(drawn)

    def _answer(self) -> Match:
        """Say how the battle stands, and where there is nothing to say of one, what else waits to be seen."""
        now = self._match()
        return self._came if self._came and now.state == "none" else now

    def _shows_runs(self, save: Save) -> bool:
        """Say whether the runs have a page. One that has begun, or left an item to pick, is never out of sight."""
        return self._runs or bool(save.prizes) or bool(save.run and save.run.started)

    def _more(self) -> bool:
        """Say whether there is an item that a win could still bring."""
        return any(items.can_improve(each, self._save.owned) for each in self._items)

    def items(self) -> ItemsPage:
        """Give the items, as their page shows them."""
        with self._lock:
            return self._shelf()

    def _shelf(self) -> ItemsPage:
        return items_page.page(crown.listed(self._save), self._items, self._save)

    def wear(self, name: str) -> ItemsPage:
        """Put an item on, or take it off when it is on. Only what is owned and can be given goes on."""
        with self._lock:
            if name in self._save.worn:
                self._keep(replace(self._save, worn=tuple(each for each in self._save.worn if each != name)))
            elif name in self._save.owned and any(each.id == name for each in self._items):
                self._keep(replace(self._save, worn=items.wear(crown.listed(self._save), self._save.worn, name)))
            return self._shelf()

    def improve(self, name: str, seen: str) -> ItemsPage:
        """Raise an item by a rarity, for its price in Shards. Nothing happens when it cannot be paid.

        `seen` is the rarity that the page showed. A second press before it showed the first buys nothing.
        """
        with self._lock:
            catalogue = items.load()
            item = items.by_name(catalogue).get(name)
            held = self._save.owned.get(name, "")
            rarity = items.next_rarity(item, held) if item and held == seen else ""
            left = items.paid(self._save.purse, catalogue.rules.improve[rarity]) if rarity else None
            if left is not None:
                self._keep(replace(self._save, purse=left, owned={**self._save.owned, name: rarity}))
            return self._shelf()

    def history(self) -> History:
        """Give the battles of the past, as the screen shows them."""
        with self._lock:
            return history.history(self._save, datetime.now().astimezone())

    def label(self, name: str, played: str) -> str:
        """Change what the save is called, and when it was last opened. Say if that could not be written."""
        with self._lock:
            self._keep(replace(self._save, name=name, played=played))
            return self._unwritten

    def opened(self, *names: str) -> Screen:
        """Take note that these entries were opened, and give the table."""
        with self._lock:
            fresh = tuple(name for name in names if name in ALL and name not in self._save.opened)
            if fresh:
                self._keep(replace(self._save, opened=(*self._save.opened, *fresh)))
            return self._shown()

    def shop(self) -> Shop:
        """Give the Store of this save."""
        with self._lock:
            return store.shop(self._save, self._prices.unlock_cost)

    def unlock(self, civ: str) -> Shop:
        """Buy a civilization for Shards, or say why not."""
        with self._lock:
            said = ""
            try:
                self._keep(unlock(self._save, civ, self._prices.unlock_cost))
            except RefusedError as error:
                said = str(error)
            return store.shop(self._save, self._prices.unlock_cost, self._unwritten or said)

    def glory(self) -> Glory:
        """Give the Glory Store of this save."""
        with self._lock:
            return store.glory_store(self._save)

    def buy(self, upgrade: str) -> Glory:
        """Buy the next level of an upgrade, or say why not."""
        with self._lock:
            said = ""
            try:
                self._keep(glory.buy(self._save, upgrade))
            except RefusedError as error:
                said = str(error)
            return store.glory_store(self._save, self._unwritten or said)

    def crowns(self) -> CrownShop:
        """Give the Crown Shop of this save."""
        with self._lock:
            return self._crown_shop("")

    def _crown_shop(self, said: str) -> CrownShop:
        return store.crown_shop(self._save, self._usable(), said, sample=self._sample)

    def buy_crown(self, upgrade: str) -> CrownShop:
        """Buy the next level of a Crown upgrade, or say why not."""
        with self._lock:
            said = ""
            try:
                self._keep(crown.buy(self._save, upgrade, self._usable(), sample=self._sample))
            except RefusedError as error:
                said = str(error)
            return self._crown_shop(self._unwritten or said)

    def refund(self) -> CrownShop:
        """Take back the Glory Store, as Second Thoughts allows it, or say why not."""
        with self._lock:
            said = ""
            try:
                self._keep(crown.refund(self._save))
            except RefusedError as error:
                said = str(error)
            return self._crown_shop(self._unwritten or said)

    def _roll(self) -> None:
        potential, chaos = progress.levels(self._save, self._prices)
        try:
            setup = Setup(self._ahead.take(potential), self._difficulty, potential, chaos=chaos)
            rolled = progress.roll_next(self._save, self._pool, self._prices, setup)
            self._keep(self._with_kindred(rolled))
            self._empty = ""
            if self._save.current:
                melee_log.rolled(self._save.current)
        except NothingToOfferError as error:
            logbook.failure("no roll", error)
            self._empty = f"{error} So no battle can be rolled."

    def _with_kindred(self, save: Save) -> Save:
        if save.current is None:
            return save
        return replace(save, current=crown.with_kindred(save.current, save, self._pool.opponents))

    def levels(self, potential: int, chaos: int) -> Screen:
        """Choose Potential and Chaos. The battle on the table keeps its map and its players.

        Raises:
            ValueError: one of them is not open yet.
        """
        with self._lock:
            self._keep(self._with_kindred(progress.set_levels(self._save, self._pool, self._prices, potential, chaos)))
            return self._shown()

    def recalculate(self, wanted: str) -> Screen:
        """Give back what was spent and pay what was earned, or with "no" leave it. This version asks only once."""
        with self._lock:
            save = replace(self._save, asked=self._version)
            self._keep(recalculated(save) if wanted == "yes" and self._asks() else save)
            return self._shown()

    def _asks(self) -> bool:
        save = self._save
        free = save.playing is None and save.run is None and self._end is None
        return bool(self._version and save.battles) and save.asked != self._version and free

    def _worn(self) -> tuple[tuple[str, str], ...]:
        """Give the items that go into the next battle, each with its rarity."""
        return tuple(items.in_battle(crown.listed(self._save), self._items, self._save.owned, self._save.worn))

    def _on(self) -> str:
        """Name the items that go into the next battle, or nothing."""
        return ", ".join(items.by_name(items.load())[name].name for name, _ in self._worn())

    def _civs(self) -> frozenset[str]:
        return have(self._save.mixing, frozenset(origins()), self._save.upgrades, all_civs=self._sample).civs

    def _own(self) -> Own:
        mine = self._mine()
        counted = f"{mine.changed} {'piece' if mine.changed == 1 else 'pieces'} changed."
        pieces = counted if mine.changed else "Unchanged."
        lock = "" if self._save.playing is None else "A battle is out"
        return Own(mine.civ, art(mine.civ), castle_unit(mine), self._on(), pieces, len(self._civs()) > 1, lock)

    def play_as(self, civ: str) -> Screen:
        """Let another civilization of yours go into battle from now on. Roll and pay stay.

        Raises:
            ValueError: it is not the player's, or a battle is out.
        """
        with self._lock:
            if self._save.playing is not None:
                raise ValueError("A battle is out")
            if civ not in self._civs():
                raise ValueError(f"Unlock the {civ} first")
            self._keep(replace(self._save, mixing=play_as(self._save.mixing, civ)))
            return self._shown()

    def _shown(self) -> Screen:
        found = self._save.current
        return Screen(
            sample=self._sample,
            notice=self._unwritten or self._notice,
            difficulties=tuple(each.title() for each in DIFFICULTIES),
            difficulty=DIFFICULTIES.index(self._difficulty),
            wins=result.wins(self._save, self._prices) if self._shows_runs(self._save) else None,
            own=self._own(),
            levels=result.levels(self._save, self._prices),
            recalculate=self._asks(),
            board=self._cards.board(found, self._save.dry, items=self._more()) if found else None,
            empty="" if found else self._empty,
            can_bring_back=self._save.previous is not None,
            menu=tuple(
                Entry(
                    name,
                    name not in self._save.opened,
                    waiting(self._save) + len(due(self._save)) if name == FEATS else 0,
                )
                for name in entries(self._save, self._usable(), sample=self._sample)
            ),
            fought=len(self._save.battles),
        )

    def screen(self) -> Screen:
        """Give what the table shows, and roll a battle if there is none."""
        with self._lock:
            if self._save.current is None:
                self._roll()
            return self._shown()

    def roll(self) -> Screen:
        """Roll the next battle."""
        with self._lock:
            self._roll()
            return self._shown()

    def back(self) -> Screen:
        """Bring back the battle before this one."""
        with self._lock:
            self._keep(progress.bring_back(self._save))
            if self._save.current:
                self._difficulty = self._save.current.difficulty
            return self._shown()

    def difficulty(self, at: int) -> Screen:
        """Set the difficulty, by its place from the easiest."""
        with self._lock:
            if 0 <= at < len(DIFFICULTIES):
                self._difficulty = DIFFICULTIES[at]
                self._keep(progress.set_difficulty(self._save, self._difficulty))
            return self._shown()

    def play(self) -> Match:
        """Take the battle on the table into the game.

        A result that the player has not seen comes first. A battle that runs is not replaced, and neither is one that
        ended without a winner until the player has said what becomes of it.
        """
        with self._lock:
            now = self._match()
            found = self._save.current
            if self._end or now.state in ("playing", "void"):
                return now
            if found is None:
                return Match("none", self._sample)
            # Pressed again while the game loads it: a new mark would leave the match that loads without pay.
            if now.state == "waiting" and self._save.playing == found and self._written in (None, self._battle_mine()):
                return replace(now, watch=True)
            try:
                started = progress.start(self._save)
            except ValueError as error:
                return Match("refused", sample=self._sample, title="Not now", lines=(str(error),))
            return self._load(started, found)

    def again(self) -> Match:
        """Write the battle that ended without a winner anew, as it was."""
        with self._lock:
            now = self._match()
            out = self._save.playing
            if self._end or self._left is None or out is None:
                return now
            return self._load(progress.load_again(self._save), out)

    def take_loss(self) -> Match:
        """Count the battle that ended without a winner as lost. It pays as every loss does."""
        with self._lock:
            now = self._match()
            if self._end or self._left is None:
                return now
            return self._settle(won=False, said=self._left)

    def _load(self, started: Save, found: Rolled) -> Match:
        said = self._start(started, found)
        return replace(said, watch=self._save.playing is not None)

    def _start(self, started: Save, found: Rolled) -> Match:
        king_draws = 0
        if not self._sample:
            try:
                ally = crown.ally_of(found, self._save, self._stock)
                battle = battle_of(found, self._pool, started.mark, self._battle_mine(), ally)
            except CannotPlayError as error:
                return Match("refused", sample=False, title="Not playable yet", lines=(str(error),))
            king_draws = battle.king_bonus.draws
            failed = self._session.play(battle=battle).error
            if failed:
                return Match("refused", sample=False, title="The battle could not be written", lines=(failed,))
        self._pretended_left = None
        melee_log.going_out(started.mark, found, self._battle_mine(), self._path)
        mine = self._mine()
        worn = tuple(Worn(*each) for each in self._worn())
        had = Taken(mine.civ, mine.swaps, field_map.spec(found).archetype, king_draws, worn, mine.lost)
        self._keep(replace(started, playing_as=had))
        self._written = self._battle_mine()
        return result.waiting(found.difficulty, sample=self._sample)

    def match(self) -> Match:
        """Say how the battle that is out stands. A result is paid the first time that it is seen."""
        with self._lock:
            return self._answer()

    def seen(self) -> Match:
        """Let go of a result that the player has seen."""
        with self._lock:
            if self._end:
                self._end = None
            else:
                self._came = None
            return self._answer()

    def drop(self) -> Match:
        """Give up waiting for the battle that is out, when the game will never say how it ended."""
        with self._lock:
            now = self._match()  # the match may have ended since the last question
            if self._end or self._left:
                return now
            self._keep(replace(self._save, playing=None))
            self._session.forget()
            return self._answer()

    def _match(self) -> Match:
        self._left = None
        if self._end:
            return self._end
        out = self._save.playing
        if out is None:
            return Match("none", self._sample)
        if self._sample:
            self._left = self._pretended_left
            return result.void(sample=True) if self._left else result.waiting(out.difficulty, sample=True)
        said, self._left = report_first(
            self._session,
            self._save.mark,
            out.difficulty,
            lambda view: self._settle(won=view.outcome == "won", said=view),
        )
        return said

    def _settle(self, *, won: bool, said: View) -> Match:
        before = self._save
        found = result.counted(before.mark, won, said)
        after, rewards = progress.settle(before, found, self._prices, self._items)
        if not before.battles:  # a save that begins with this version has nothing to recalculate
            after = replace(after, asked=self._version)
        self._keep(after)
        melee_log.settled(before.mark, won, rewards, self._path)
        marks = result.wins(after, self._prices) if self._shows_runs(after) else None
        self._end = result.ended(before, after, rewards, marks, sample=self._sample, played=said.difficulty)
        return self._end

    def pretend(self, outcome: Pretended) -> Match:
        """Put a made-up result in the place of the game's. Only with sample data."""
        with self._lock:
            out = self._save.playing
            if not self._sample or out is None:
                return self._match()
            # In a made-up loss after a fight the first enemy had fallen.
            fell = tuple(place == 0 for place in range(len(out.enemies)))
            if outcome == "no result":
                self._pretended_left = View("no winner", defeated=fell)
                return self._match()
            fell = fell if outcome == "lost" else ()
            return self._settle(won=outcome == "won", said=View(outcome, defeated=fell))
