"""The slides of the test, before and after each mission of its two campaigns."""

from dataclasses import dataclass

from ror_missions.mod import Json, slide
from ror_missions.wording import forms

LENGTHS = (450, 800, 1500, 2500, 3700)  # Our longest intro has 3680 letters.
SHOW_SECONDS, SOUND_SECONDS, TONE_SECONDS = 10, 48, 4  # A slide of the show, its sound, and each tone of it.
QUIET, SHOW = "canticle_text_silence", "canticle_text_tones"


@dataclass(frozen=True)
class Part:
    """The slides before and after one mission. All are in our real box, where no other is named."""

    before: list[dict[str, Json]]
    after: list[dict[str, Json]]
    sound: str = QUIET  # What plays during the slides before the mission.


def _groups(letters: str) -> dict[str, Json]:
    return slide("\n".join(forms.group(letter) for letter in letters))


def _clean(ladder: tuple[int, ...]) -> list[dict[str, Json]]:
    """Give the long texts, then every clean form, then a text that starts with a colour."""
    return [
        *(slide(forms.story(length)) for length in ladder),
        *(_groups(letters) for letters in ("C", "S", "N", "L", "VE")),
        slide(forms.ruler(2500)),
        slide(forms.coloured_first("RED", "slide before")),
    ]


def _after_clean() -> list[dict[str, Json]]:
    return [_groups("CS"), _groups("NL"), slide(f"{forms.group('V')}\n{forms.group('E')}\n{forms.ruler(300)}")]


def _show() -> list[dict[str, Json]]:
    """Give three slides over one sound that goes up a tone every few seconds."""
    return [
        slide(
            f"Show, slide {number} of 3. One sound plays: it goes up a tone every {TONE_SECONDS} seconds.\n"
            + "Does it go on over the change of the slide, start again, or stop?",
            seconds=SHOW_SECONDS,
        )
        for number in (1, 2, 3)
    ]


def _red_font() -> dict[str, Json]:
    """Use the field `Font`, which some slides of the game have, with a colour that nobody can miss."""
    colour: Json = {"r": 255, "g": 60, "b": 60, "a": 1.0}
    made = slide("F font field: the whole slide asks for red letters with a red outline")
    made["Font"] = {"TextColor": colour, "TextOutlineColor": colour}
    return made


def _coloured(*colours: str) -> list[dict[str, Json]]:
    return [slide(forms.coloured_first(colour, "slide")) for colour in colours]


def rome() -> list[Part]:
    """The three missions of Return of Rome: clean, colour first, and risky."""
    return [
        Part([*_clean(LENGTHS), _red_font()], _after_clean()),
        Part(_show(), _coloured("YELLOW"), SHOW),
        Part([slide(forms.group("M") + "\n" + forms.group("H")), _groups("IU")], _coloured("GREY")),
    ]


def aoe2() -> list[Part]:
    """The two missions of AoE2 DE: clean, and colour first."""
    return [Part(_clean((450, 1500, 3700)), _after_clean()), Part(_coloured("RED", "BLUE"), _coloured("YELLOW"))]
