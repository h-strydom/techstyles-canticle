"""Draws the pictures of a campaign: its map in the book of Return of Rome, and the sheet behind a mission's intro.

The book is a picture of the installed game, with blank pages. The maps are those that AoE1 DE shows.
"""

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

BOOK = Path("widgetui", "textures", "campaign", "campaign_selection", "cam_overview_bg.dds")
MARGIN = 640  # The screen shows 3840 of the 5120 pixels of the book, from here on.
PAGE = ((2032, 160), (4128, 602), (3616, 2096), (1120, 1296))  # The corners of the right page, clockwise.
INK, PAPER, TONE = (70, 45, 25), (255, 246, 228), (190, 158, 118)
FADE = 60  # So far from its edge the map begins, in pixels of the map.
SHEET = (1920, 1080)
MAP_ON_SHEET = (820, 190, 1840, 764)
FONT = Path("resources", "_common", "fonts", "georgiab.ttf")  # A font of the installed game.
BAR, LETTERS, GOLD = (960, 70), 40, (240, 222, 180)  # The middle of the bar at the top of the sheet, and its title.

type Point = tuple[float, float]


def _solved(rows: list[list[float]]) -> list[float]:
    """Solve linear equations. The last number of each row is the right side."""
    for place in range(len(rows)):
        best = max(range(place, len(rows)), key=lambda row: abs(rows[row][place]))
        rows[place], rows[best] = rows[best], rows[place]
        first = [value / rows[place][place] for value in rows[place]]
        rows[place] = first
        for other, row in enumerate(rows):
            if other != place:
                rows[other] = [value - row[place] * mine for value, mine in zip(row, first, strict=True)]
    return [row[-1] for row in rows]


def _corners(size: tuple[int, int]) -> tuple[Point, ...]:
    width, height = size
    return ((0, 0), (width, 0), (width, height), (0, height))


def _perspective(come: tuple[Point, ...], go: tuple[Point, ...]) -> list[float]:
    """Give the eight numbers of the perspective that brings four corners onto four others."""
    rows: list[list[float]] = []
    for (x, y), (u, v) in zip(come, go, strict=True):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y, u], [0, 0, 0, x, y, 1, -v * x, -v * y, v]]
    return _solved(rows)


def on_page(point: Point, size: tuple[int, int]) -> Point:
    """Say where a point of the map lies on the screen, in its 3840 x 2160 units."""
    a, b, c, d, e, f, g, h = _perspective(_corners(size), PAGE)
    x, y = point
    deep = g * x + h * y + 1
    return (a * x + b * y + c) / deep - MARGIN, (d * x + e * y + f) / deep


def in_the_book(chart: Image.Image, game: Path) -> Image.Image:
    """Draw a map in sepia on the right page of the blank book."""
    with Image.open(game / BOOK) as opened:
        book = opened.convert("RGB")
    grey = ImageOps.autocontrast(ImageOps.grayscale(chart), cutoff=2)
    drawn = ImageOps.colorize(grey, INK, PAPER, mid=TONE)
    seen = Image.new("L", chart.size, 0)
    width, height = chart.size
    ImageDraw.Draw(seen).rectangle((FADE, FADE, width - FADE, height - FADE), fill=235)
    seen = seen.filter(ImageFilter.GaussianBlur(FADE / 2))
    way = _perspective(PAGE, _corners(chart.size))
    drawn, seen = (
        each.transform(book.size, Image.Transform.PERSPECTIVE, way, Image.Resampling.BICUBIC) for each in (drawn, seen)
    )
    return Image.composite(ImageChops.multiply(book, drawn), book, seen)


def _sized(picture: Image.Image, width: int, height: int) -> Image.Image:
    return picture.convert("RGB").resize((width, height), Image.Resampling.LANCZOS)  # pyright: ignore[reportUnknownMemberType] Pillow leaves a part of it without a type


def sheet(chart: Image.Image, title: str, screen: Path, game: Path) -> Image.Image:
    """Lay the map of a mission in its frame on the paper of AoE1 DE, with the title in the bar at the top.

    The left side stays free for the text. The game has no place for a title on such a page, so it is in the picture.
    """
    with Image.open(screen / "paper.webp") as paper, Image.open(screen / "frame.webp") as opened:
        made = _sized(paper, *SHEET)
        frame = opened.convert("RGB")
    width, height = made.size
    # The paper has a list on its left half. The frame is the same on both sides, so the right half stands in for it.
    right = made.crop((width // 2, 0, width, height))
    made.paste(ImageOps.mirror(right), (0, 0))
    left, top, end, low = MAP_ON_SHEET
    across, down = (end - left) / frame.width, (low - top) / frame.height
    made.paste(_sized(frame, end - left, low - top), (left, top))
    inner = _sized(chart, round(chart.width * across), round(chart.height * down))
    made.paste(inner, (left + (end - left - inner.width) // 2, top + (low - top - inner.height) // 2))
    letters = ImageFont.truetype(BytesIO((game / FONT).read_bytes()), LETTERS)
    ImageDraw.Draw(made).text(BAR, title, GOLD, letters, anchor="mm")
    return made
