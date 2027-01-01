"""Your Civs as the screen asks for it: the words of each place and piece, and what the player does with them."""

from dataclasses import replace
from functools import cached_property
from typing import final

from crucible.civs.load import load
from crucible.civs.model import VERSIONS, Piece
from crucible.civs.parts import TEAM
from crucible.civs.words import Words
from crucible.complexity.stands import Stands
from crucible.melee.glory import earned
from crucible.melee.save import Save
from crucible.mixing import beside, change, facts, limits, lost
from crucible.mixing.double import in_all
from crucible.mixing.have import Have, have, main_civ
from crucible.mixing.places import ADDABLE, Place, best
from crucible.mixing.stock import Stock
from crucible.mixing.versions import owned
from crucible.scenario_objects import icon_of
from crucible.screen import values
from crucible.screen.board import art
from crucible.screen.melee import Melee

KINDS: dict[str, values.Kind] = {"unit": "uu", "technology": "ut", "bonus": "bonus", "team": "team"}
ORDER = ("uu", "ut", "bonus", "team")
LABELS = {"uu": "Castle unit", "bonus": "Civ bonus", "team": "Team bonus"}
ADDED = "added:"  # the key of the place beside the own ones, with its kind
ADDED_LABELS = {"unit": "Second unit", "team": "Second team bonus"}
TAGS = {"cavalry_archer": "Cavalry archer", "naval": "Navy", "defensive": "Defence"}
# The sign that the game gives a unique technology of each age.
TECH_SIGNS = {"castle": "t33", "imperial": "t107"}


def _stands(slot: Place, piece: Piece, version: str) -> Stands:
    """Give a piece in a place as the room counts it: an added one has no own piece behind it."""
    twice = slot.twice and piece.key == slot.piece.key
    return Stands(piece, None if slot.added else slot.own, version, slot.age, twice)


@final
class Civs:
    """One player on Your Civs. The save is that of the table, which holds it."""

    def __init__(self, melee: Melee) -> None:
        self._melee = melee

    # Read at the first look, as the table needs none of it.
    @cached_property
    def _stock(self) -> Stock:
        return self._melee.stock or Stock(load(), frozenset(), frozenset())

    @cached_property
    def _facts(self) -> facts.Facts:
        return facts.load()

    @cached_property
    def _words(self) -> Words:
        return Words(self._stock.catalogue)

    @cached_property
    def _by_civ(self) -> dict[str, tuple[Piece, ...]]:
        """Give each civilization's pieces that have a place: of the unique units only the Castle's, the first."""
        found: dict[str, list[Piece]] = {}
        for piece in self._stock.catalogue.pieces.values():
            mine = found.setdefault(piece.civ, [])
            if piece.slot != "unit" or all(each.slot != "unit" for each in mine):
                mine.append(piece)
        return {civ: tuple(sorted(found[civ], key=_order)) for civ in sorted(found)}

    def _have(self, save: Save) -> Have:
        return have(
            save.mixing,
            frozenset(self._by_civ),
            save.upgrades,
            all_civs=self._melee.sample,
            more_swaps=earned(save).swaps,
        )

    def _said(self, piece: Piece, version: str) -> tuple[str, str]:
        """Give the name of a piece, which a bonus has none of, and what it does."""
        if piece.slot == "unit":
            return piece.versions["normal"][0].on[0], self._facts.pieces[piece.key].said
        card = self._words.card(piece, version)
        if piece.slot == "technology":
            return piece.technology, card.split(" Age). ", 1)[-1]
        return "", card.replace(TEAM, "") if piece.slot == "team" else card  # labelled as a team bonus

    def _counted(self, slot: Place) -> Piece:
        """Give the piece of a place with the numbers that the game is given, where it counts twice."""
        if not slot.twice:
            return slot.piece
        given = in_all(slot.piece.versions[slot.version], self._stock.catalogue.prices)
        return replace(slot.piece, versions={**slot.piece.versions, slot.version: given})

    def _gone_with(self, save: Save, slot: Place) -> str:
        """Name your unit if it is swapped out and this own technology of yours goes with it.

        Such a technology trains the unit in one more place, so it would bring back what was taken away.
        """
        piece = slot.piece
        if piece.slot != "technology" or piece.civ != slot.own.civ:
            return ""
        catalogue = self._stock.catalogue
        research = catalogue.technologies.get(piece.technology, ())
        for swap in save.mixing.of(piece.civ).swaps:
            own = catalogue.piece(swap.base)
            units: tuple[str, ...] = next((each.on for each in own.versions["normal"] if each.do == "train"), ())
            found = catalogue.elite_of(units)
            if own.slot == "unit" and found and set(research) & set(found.made_by):
                return "".join(units[:1])  # the unit, before its Elite form
        return ""

    def _picture(self, piece: Piece, age: str = "") -> str:
        if piece.slot == "unit":
            number = self._stock.catalogue.things[piece.versions["normal"][0].on[0]][0]
            return f"u{icon_of(number)}"
        return TECH_SIGNS.get(age or piece.age, "")

    def _tag(self, piece: Piece) -> tuple[str, str]:
        tag = self._facts.pieces[piece.key].tag
        return tag, TAGS.get(tag, tag.capitalize())

    def _raise(self, save: Save, slot: Place) -> values.Raise | None:
        piece = slot.piece
        version = change.next_version(save.mixing, piece)
        if not version or piece.slot == "unit":
            return None
        lock = change.improve_lock(save, self._stock, self._have(save), self._facts, slot.own.key)
        level = _level(version)
        return values.Raise(level, self._said(piece, version)[1], self._facts.shards(piece.key, version), lock)

    def _owned(self, save: Save, slot: Place) -> tuple[values.Owned, ...]:
        found = owned(self._stock, save.mixing, slot)
        if len(found) < 2:  # noqa: PLR2004 with one there is nothing to choose
            return ()
        mine, base = self._have(save), slot.own.key
        return tuple(
            values.Owned(
                _level(each),
                change.version_lock(self._stock, mine, save.mixing, base, each),
                limits.takes(self._stock, mine, _stands(slot, slot.piece, each)),
            )
            for each in found
        )

    def _place(self, save: Save, slot: Place) -> values.Place:
        piece = slot.piece
        kind = KINDS[slot.own.slot]
        label = f"{slot.own.age.capitalize()} tech" if kind == "ut" else LABELS[kind]
        name, text = self._said(self._counted(slot), slot.version)
        if gone := self._gone_with(save, slot):
            text = f"{text}. Gone while your {gone} is swapped out."
        tiers: tuple[values.Level, ...] = (
            () if piece.slot == "unit" else tuple(_level(each) for each in VERSIONS if each in piece.versions)
        )
        tag, tag_name = self._tag(piece)
        double, double_lock = self._double(save, slot)
        return values.Place(
            key=f"{ADDED}{slot.own.slot}" if slot.added else slot.own.key,
            kind=kind,
            label=ADDED_LABELS[slot.own.slot] if slot.added else label,
            name=name,
            text=text,
            tag=tag,
            tag_name=tag_name,
            civ=piece.civ,
            art=art(piece.civ),
            picture=self._picture(piece, slot.age),
            swapped=slot.added or piece.key != slot.own.key,
            fixed=slot.own.slot == "team" and not self._have(save).levels.team_bonus,
            shut=not slot.added and slot.own.slot not in self._have(save).places,
            level=_level(slot.version),
            tiers=tiers if len(tiers) > 1 else (),
            age=slot.age,
            next=self._raise(save, slot),
            owned=self._owned(save, slot),
            added=slot.added,
            double=double,
            double_lock=double_lock,
            cost=limits.takes(self._stock, self._have(save), _stands(slot, piece, slot.version)),
        )

    def _double(self, save: Save, slot: Place) -> tuple[str, str]:
        """Give the words of the button for Twice Blessed and why it cannot be pressed, for a bonus that has one."""
        mine = self._have(save)
        if slot.added or slot.own.slot != "bonus" or not mine.levels.twice_blessed:
            return "", ""
        counted = save.mixing.of(save.mixing.civ).twice == slot.own.key
        words = "Counts twice: x2" if counted else "Count twice: x2"
        return words, beside.twice_lock(self._stock, mine, save.mixing, slot.own.key)

    def _empty(self, save: Save, kind: str) -> values.Place:
        """Give the place beside the own ones that nothing stands in yet."""
        civ = save.mixing.civ
        return values.Place(
            key=f"{ADDED}{kind}",
            kind=KINDS[kind],
            label=ADDED_LABELS[kind],
            name="",
            text="Pick one",
            tag="",
            tag_name="",
            civ=civ,
            art=art(civ),
            picture="",
            swapped=False,
            fixed=False,
            shut=False,
            level="normal",
            tiers=(),
            age="",
            next=None,
            owned=(),
            added=True,
            double="",
            double_lock="",
            cost=0,
        )

    def _places(self, save: Save, civ: str) -> tuple[values.Place, ...]:
        """Give the own places, then those beside them that are open or filled."""
        found = [self._place(save, each) for each in self._slots(save, civ)]
        mine = self._have(save)
        for kind in ADDABLE:
            if stands := beside.added(self._stock, save.mixing, kind):
                found.append(self._place(save, stands))
            elif beside.is_open(mine, kind):
                found.append(self._empty(save, kind))
        return tuple(found)

    def _base(self, save: Save, place: str) -> str:
        """Give the key that the core knows a place by."""
        if not place.startswith(ADDED):
            return place
        stands = beside.added(self._stock, save.mixing, place.removeprefix(ADDED))
        if stands is None:
            raise ValueError("Nothing stands there.")
        return stands.own.key

    def _slots(self, save: Save, civ: str) -> list[Place]:
        """Give the places of a civilization as the screen lays them out."""
        own = {each.key for each in self._by_civ[civ]}
        found = change.places(self._stock, save.mixing, civ)
        return sorted((each for each in found if each.own.key in own), key=lambda each: _order(each.own))

    def _changes(self, save: Save, civ: str) -> tuple[str, ...]:
        """Say what your version of a civilization changes, a line each."""
        found: list[str] = []
        added = [each for each in change.places(self._stock, save.mixing, civ) if each.added]
        for slot in (*self._slots(save, civ), *added):
            if not slot.changed:
                continue
            name, text = self._said(slot.piece, slot.version)
            notes = [f"from the {slot.piece.civ}"] if slot.piece.civ != civ else []
            notes += ["added"] if slot.added else []
            notes += [slot.version.capitalize()] if slot.version != "normal" else []
            notes += [f"in the {slot.age.capitalize()} Age"] if slot.age != slot.piece.age else []
            notes += ["x2"] if slot.twice else []
            found.append(f"{f'{name}: {text}' if name else text} ({', '.join(notes)})")
        if art_of := save.mixing.of(civ).lost:
            found.append(f"Lost Art: {art_of}")
        return tuple(found)

    def _card(self, save: Save, mine: Have, civ: str) -> values.YourCiv:
        pieces = self._by_civ[civ]
        every = [each for each in self._stock.catalogue.pieces.values() if each.civ == civ]
        return values.YourCiv(
            name=civ,
            art=art(civ),
            owned=civ in mine.civs,
            changed=bool(self._changes(save, civ)),
            bonuses=tuple(self._said(each, "normal")[1] for each in pieces if each.slot == "bonus"),
            units=", ".join(self._said(each, "normal")[0] for each in every if each.slot == "unit"),
            techs=", ".join(each.technology for each in pieces if each.slot == "technology"),
            team=", ".join(self._said(each, "normal")[1] for each in pieces if each.slot == "team"),
        )

    def _shown(self, save: Save, notice: str) -> values.YourCivs:
        mine, civ = self._have(save), save.mixing.civ
        return values.YourCivs(
            sample=self._melee.sample,
            notice=notice or limits.overrun(self._stock, mine, save.mixing),
            civ=civ,
            art=art(civ),
            civs=tuple(self._card(save, mine, each) for each in self._by_civ),
            changes=self._changes(save, civ),
            used=limits.used(self._stock, mine, change.places(self._stock, save.mixing, civ)),
            room=limits.room_of(self._stock, mine, civ),
            crowns=save.purse.get("crowns", 0),
            shards=change.shards(save),
            any_age=mine.any_age,
            places=self._places(save, civ),
            lost_art=values.LostArt(
                "" if mine.lost_arts else change.NOT_OPEN,
                save.mixing.of(civ).lost,
                lost.arts(self._stock.catalogue, civ),
            ),
        )

    def your_civs(self) -> values.YourCivs:
        """Give what Your Civs shows. It opens on the civilization that goes into battle."""
        opened = self._melee.change(lambda save: change.choose(save, self._have(save), main_civ(save.mixing)))
        return self._shown(*opened)

    def choose(self, civ: str) -> values.YourCivs:
        """Take another civilization to change. The one that goes into battle stays."""
        return self._shown(*self._melee.change(lambda save: change.choose(save, self._have(save), civ)))

    def swap(self, place: str, key: str) -> values.YourCivs:
        """Lock a piece into a place. With the place's own it goes back, and one beside them leaves with no key."""
        if place.startswith(ADDED):
            kind = place.removeprefix(ADDED)
            made = self._melee.change(lambda save: beside.add(save, self._stock, self._have(save), kind, key))
        else:
            made = self._melee.change(lambda save: change.swap(save, self._stock, self._have(save), place, key))
        return self._shown(*made)

    def twice(self, place: str) -> values.YourCivs:
        """Let the bonus of a place count twice, or once again."""
        made = self._melee.change(lambda save: beside.twice(save, self._stock, self._have(save), place))
        return self._shown(*made)

    def lost_art(self, name: str) -> values.YourCivs:
        """Take a Lost Art, or with no name give it back."""
        made = self._melee.change(lambda save: beside.lost_art(save, self._stock, self._have(save), name))
        return self._shown(*made)

    def set_age(self, place: str, age: str) -> values.YourCivs:
        """Move a unique technology to another age."""
        made = self._melee.change(lambda save: change.set_age(save, self._stock, self._have(save), place, age))
        return self._shown(*made)

    def set_version(self, place: str, version: str) -> values.YourCivs:
        """Let a version that you have stand in a place."""
        made = self._melee.change(
            lambda save: change.set_version(save, self._stock, self._have(save), self._base(save, place), version)
        )
        return self._shown(*made)

    def improve(self, place: str) -> values.YourCivs:
        """Pay shards for the next version of the piece in a place."""
        made = self._melee.change(
            lambda save: change.improve(save, self._stock, self._have(save), self._facts, self._base(save, place))
        )
        return self._shown(*made)

    def options(self, place: str) -> values.Options:
        """Give every piece of the kind of a place, the civilization's own first, then every other civilization's."""
        save, _ = self._melee.change(lambda save: save)
        mine = self._have(save)
        if place.startswith(ADDED):
            return self._beside(save, mine, place.removeprefix(ADDED))
        slot = next((each for each in self._slots(save, save.mixing.civ) if each.own.key == place), None)
        if slot is None:
            raise ValueError("No such place.")
        others = [
            piece
            for civ, pieces in self._by_civ.items()
            if civ != save.mixing.civ
            for piece in pieces
            if piece.slot == slot.own.slot
        ]
        return values.Options(tuple(self._option(save, mine, slot, each) for each in (slot.own, *others)))

    def _beside(self, save: Save, mine: Have, kind: str) -> values.Options:
        """Give what can stand beside the own pieces of a kind: nothing, then every other civilization's."""
        civ = save.mixing.civ
        stands = beside.added(self._stock, save.mixing, kind)
        empty = values.Option("", civ, "", "Nothing", "", "", "", own=True, current=stands is None, lock="", cost=0)
        found: list[values.Option] = [empty]
        for other, pieces in self._by_civ.items():
            for piece in pieces:
                if other == civ or piece.slot != kind:
                    continue
                current = stands is not None and stands.piece.key == piece.key
                name, text = self._said(piece, stands.version if stands and current else "normal")
                tag, tag_name = self._tag(piece)
                picture = self._picture(piece) if kind == "unit" else ""
                lock = "" if current else beside.lock(self._stock, mine, save.mixing, kind, piece.key)
                version = stands.version if stands and current else "normal"
                cost = limits.takes(self._stock, mine, Stands(piece, None, version))
                option = values.Option(
                    piece.key,
                    other,
                    name,
                    text,
                    tag,
                    tag_name,
                    picture,
                    own=False,
                    current=current,
                    lock=lock,
                    cost=cost,
                )
                found.append(option)
        return values.Options(tuple(found))

    def _option(self, save: Save, mine: Have, slot: Place, piece: Piece) -> values.Option:
        own = piece.key == slot.own.key
        current = piece.key == slot.piece.key
        version = slot.version if current else best(self._stock, save.mixing, piece, "normal") or "normal"
        name, text = self._said(piece, version)
        tag, tag_name = self._tag(piece)
        lock = "" if own else change.lock(self._stock, mine, save.mixing, slot.own.key, piece.key)
        return values.Option(
            key=piece.key,
            civ=piece.civ,
            name=name,
            text=text,
            tag=tag,
            tag_name=tag_name,
            picture=self._picture(piece) if slot.own.slot in ("unit", "technology") else "",
            own=own,
            current=current,
            lock="" if current else lock,
            # What comes into a place comes in Normal.
            cost=limits.takes(self._stock, mine, _stands(slot, piece, version if current else "normal")),
        )


def _level(version: str) -> values.Level:
    return "perfect" if version == "perfect" else "improved" if version == "improved" else "normal"


def _order(piece: Piece) -> tuple[int, bool]:
    """Sort the places as the screen has them: unit, Castle tech, Imperial tech, bonuses, team bonus."""
    return ORDER.index(KINDS[piece.slot]), piece.age == "imperial"
