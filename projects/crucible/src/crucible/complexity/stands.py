"""One piece in a player's version of a civilization."""

from dataclasses import dataclass

from crucible.civs.model import Piece


@dataclass(frozen=True)
class Stands:
    """`own` is the piece whose slot this has, or none for one that is added beside the own ones."""

    piece: Piece
    own: Piece | None
    version: str = "normal"
    age: str = ""  # Of a unique technology, where it is not that of the piece.
    twice: bool = False

    @property
    def borrowed(self) -> bool:
        return self.own is None or self.own.key != self.piece.key
