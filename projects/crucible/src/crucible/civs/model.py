"""A piece of a civilization. The words on its card and what it does come from the same effects."""

from collections.abc import Mapping
from dataclasses import dataclass, field

VERSIONS = ("normal", "improved", "perfect")
AGES = ("dark", "feudal", "castle", "imperial")
SLOTS = ("unit", "bonus", "team", "technology")


@dataclass(frozen=True)
class Effect:
    """One thing that a piece does. `do` is the verb; the rest says to whom, how much and from when.

    Targets are names of `things.json`, or "@name" of `groups.json`, or "class:name".
    """

    do: str
    stat: str = ""
    damage_class: str = ""
    on: tuple[str, ...] = ()
    but: tuple[str, ...] = ()
    by: tuple[str, ...] = ()
    source: tuple[str, ...] = ()
    at: tuple[str, ...] = ()
    technologies: tuple[str, ...] = ()
    but_technologies: tuple[str, ...] = ()
    resources: tuple[str, ...] = ()
    value: float | None = None
    sets: float | None = None
    times: float | None = None
    from_age: str = ""
    within: int = 0
    total: bool = False
    equal_ground: bool = False
    team: bool = False
    uncapped: bool = False  # No cap cuts it: what it says is what it gives.


@dataclass(frozen=True)
class Proof:
    """Where a result is written that shows this version working in the game."""

    results: str  # A path in the repository.
    match: str  # What the results call the match.
    effects: str  # The digest of the effects that the match showed. Other effects have no proof.
    level: int = 1  # The highest level that the match showed, of what has levels.
    delivered: str = ""  # For a piece: the digest of the script that the match gave.
    targets: str = ""  # For a piece: the digest of the numbers that its targets stood for.
    game: str = ""  # For a piece: the version of the game that played the match.


@dataclass(frozen=True)
class AllySeen:
    """A person's yes for the part that an ally gets, which no match of the bench can give."""

    match: str
    saw: str
    given: str  # The digest of what the ally was given.
    game: str
    date: str


@dataclass(frozen=True)
class Elite:
    """What the data of the game says about a unit with an Elite form. All are numbers of the game."""

    research: int  # The technology that brings the Elite form.
    made_by: tuple[int, ...]  # The technologies that let its civilization train the unit.
    units: tuple[int, ...]  # What they switch on.
    at: int  # The building where it is researched, and the unit trained.
    places: tuple[tuple[int, int], ...]  # Each form that is trained there, and which of its places to be trained it is.
    does: tuple[tuple[int, int, int, int, float], ...]  # The effects of the research, as the game stores them.


@dataclass(frozen=True)
class Borrowed:
    """Commands of the game's own data, and the parts that a card says for them."""

    says: tuple[tuple[str, str, str], ...]  # Change, what and who.
    # Age (0 is the Dark Age), command of XS, its target, what of it, and the value.
    commands: tuple[tuple[int, str, int, str, float], ...]
    # The same from the data alone: also what `commands` drops and no other effect of the piece says.
    expects: tuple[tuple[int, str, int, str, float], ...] = ()


@dataclass(frozen=True)
class Trained:
    """Where the data of the game trains a unit without an Elite form. All are numbers of the game."""

    at: int  # The building.
    places: tuple[tuple[int, int], ...]  # Each form that is trained there, and which of its places to be trained it is.
    age: int = 0  # The age in which its own civilization gets it, by its place in `AGES`.


@dataclass(frozen=True)
class Piece:
    """A part of a civilization that can be given to another one."""

    civ: str
    id: str
    slot: str
    versions: Mapping[str, tuple[Effect, ...]]
    technology: str = ""
    age: str = ""
    proofs: Mapping[str, Proof] = field(default_factory=dict[str, Proof])
    proposed: bool = False  # The owner has not taken it yet, so it is never offered.
    needs: str = ""  # What a civilization has to have before it is offered this.

    @property
    def key(self) -> str:
        """The name of this piece among all pieces."""
        return f"{self.civ.lower()}/{self.id}"


@dataclass(frozen=True)
class Group:
    """A list of ours, so that an effect can name many things at once."""

    names: tuple[str, ...]  # What a card says for it: one word for all, or the words that make it up.
    things: tuple[str, ...] = ()
    technologies: tuple[str, ...] = ()
    every: str = ""  # "building" or "unit": all of them.
