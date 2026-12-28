"""Small letters of 3 by 5 points for the captions of the pictures."""

from crucible.maps.png import Colour, Picture

# Each letter is five rows of three points, one digit per row, the left point worth 4.
_SIGNS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789,.- "
_ROWS = (
    "25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 "
    "55655 44447 57755 65555 25552 65644 25563 65655 34216 72222 "
    "55557 55552 55775 55255 55222 71247 75557 26227 61247 61216 "
    "55711 74616 34757 71222 75757 75716 00024 00002 00700 00000 "
)
_FORMS = dict(zip(_SIGNS, _ROWS.split(), strict=True))

SCALE = 2  # points of the picture for one point of a letter


def write(picture: Picture, at: tuple[int, int], text: str, colour: Colour) -> None:
    """Write a line of text. A sign without a form is left empty."""
    x, y = at
    for place, letter in enumerate(text.upper()):
        for row, bits in enumerate(_FORMS.get(letter, "00000")):
            for column in range(3):
                if int(bits) & (4 >> column):
                    picture.box(x + (place * 4 + column) * SCALE, y + row * SCALE, SCALE, SCALE, colour)
