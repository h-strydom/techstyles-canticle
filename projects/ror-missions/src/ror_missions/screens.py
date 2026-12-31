"""Says how the screen of each campaign looks. `screens.json` holds it."""

import json
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from ror_missions.cursor import UnreadableError


class Pin(TypedDict):
    at: list[float]
    icon: NotRequired[str]  # A pin of Return of Rome, or
    sprite: NotRequired[str]  # a unit or building of AoE1 DE, with
    frame: NotRequired[int]  # which of its pictures, and
    scale: NotRequired[float]  # how large it stands in its pin.
    size: NotRequired[int]
    label: NotRequired[str]  # Where the name stands: "below", or "above".


class Screen(TypedDict):
    """The mission whose map shows the whole land, the colour of the pins, and where each mission lies on that map."""

    map: int
    colour: str
    missions: list[Pin]
    finished: NotRequired[bool]  # Seen in the game and ready to play: `install` takes it without being named.
    testing: NotRequired[bool]  # Built for the owner to try. Nobody else gets it unasked.


def screen_of(slug: str) -> Screen:
    """Say how the screen of a campaign looks.

    Raises:
        UnreadableError: nobody has said it yet.
    """
    known = cast("dict[str, Screen]", json.loads(Path(__file__).with_name("screens.json").read_text(encoding="utf-8")))
    if slug not in known:
        raise UnreadableError(f"screens.json does not say how the screen of {slug} looks.")
    return known[slug]


def figure_of(pin: Pin, colour: str) -> str:
    """Name the picture that a pin of AoE1 DE is drawn from. Another unit, picture or colour is another file."""
    sprite = Path(pin.get("sprite", "")).stem.casefold().removesuffix("_x4").replace("_", "-")
    return f"{sprite}-{pin.get('frame', 0)}-{colour}"


def figure_file(pin: Pin, colour: str) -> Path:
    """Say where the picture lies, in the folder of what we keep of AoE1 DE."""
    return Path("pins", f"{figure_of(pin, colour)}.webp")
