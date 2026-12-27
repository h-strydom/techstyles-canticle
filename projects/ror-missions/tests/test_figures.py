"""The pins that we draw: figures of AoE1 DE, cut into the repository, and made into pins without that game."""

import struct
from pathlib import Path
from typing import cast

import pytest
from PIL import Image

from ror_missions.cursor import UnreadableError
from ror_missions.figures import figure
from ror_missions.kept import KEPT
from ror_missions.mod import check
from ror_missions.pins import STATES, draw
from ror_missions.screens import figure_file, screen_of

CAMPAIGNS = (
    "ascent-of-egypt",
    "glory-of-greece",
    "voices-of-babylon",
    "yamato",
    "reign-of-the-hittites",
    "the-rise-of-rome",
    "ave-caesar",
    "imperium-romanum",
    "enemies-of-rome",
    "the-first-punic-war",
)
RED, BLUE = (200, 0, 0), (0, 0, 200)


@pytest.mark.parametrize("slug", CAMPAIGNS)
def test_the_repository_holds_every_figure_that_a_screen_asks_for(slug: str) -> None:
    screen = screen_of(slug)
    for pin in screen["missions"]:
        if "sprite" in pin:
            with Image.open(KEPT / figure_file(pin, screen["colour"])) as kept:
                assert kept.getbbox() == (0, 0, *kept.size)
                assert kept.width <= 300
                assert kept.height <= 220


@pytest.mark.parametrize("content", [None, b"no picture", b"RIFF\x40\0\0\0WEBPVP8L"], ids=["missing", "other", "cut"])
def test_a_figure_that_cannot_be_read_is_found_by_the_check(content: bytes | None, tmp_path: Path) -> None:
    screen = screen_of("ave-caesar")
    if content is not None:
        for pin in screen["missions"]:
            if "sprite" in pin:
                path = tmp_path / figure_file(pin, screen["colour"])
                path.parent.mkdir(parents=True)
                _ = path.write_bytes(content)
    with pytest.raises(UnreadableError, match="ror-missions keep"):
        check("Ave Caesar", tmp_path, kept=tmp_path)


def _unit(rows: list[bytes], shadow: list[bytes], width: int) -> bytes:
    """Write a file of a unit with one picture and its shadow, both with their feet at the lower left."""
    height, start = len(rows), 32
    table, shadows = start, start + 32
    content = bytearray()
    entries = b""
    for lines, kind in ((rows, 1 << 16), (shadow, 2 << 24)):
        outline = shadows + 32 + len(content)
        content += struct.pack("<HH", 0, 0) * height
        orders = shadows + 32 + len(content)
        place = orders + 4 * height
        content += b"".join(struct.pack("<I", place + sum(map(len, lines[:row]))) for row in range(height))
        content += b"".join(lines)
        entries += struct.pack("<IIIIiiii", orders, outline, 0, kind, width, height, 0, height)
    head = b"4.0X" + struct.pack("<HHHHIII", 1, 0, 1, 1, 0, table, shadows)
    return head.ljust(start, b"\0") + entries + content


def test_cuts_a_figure_in_the_colour_of_a_player(tmp_path: Path) -> None:
    sprites, palettes = tmp_path / "Assets" / "SLP", tmp_path / "Assets" / "Palettes"
    sprites.mkdir(parents=True)
    palettes.mkdir(parents=True)
    _ = (palettes / "palettes.conf").write_text("1, units.pal\n", encoding="utf-8")
    for name, colour in (("units.pal", RED), ("playercolor_teal.pal", BLUE)):
        _ = (palettes / name).write_text("JASC-PAL\n0100\n1\n" + " ".join(map(str, colour)) + "\n", encoding="utf-8")
    # Four points: one copied, one in the player's colour, one skipped, one filled. Below them the shadow.
    row = bytes([0x04, 0, 0x16, 0, 0x05, 0x17, 0, 0x0F])
    nothing, dark = bytes([0x0F]), bytes([0x17, 32, 0x0F])
    _ = (sprites / "u_x4.SLP").write_bytes(_unit([row, nothing], [nothing, dark], 4))

    cut = figure(tmp_path, "u_x4.slp", 0, "cyan")

    assert cut.width == 300  # As wide as a pin takes it.

    def pixel(x: int, y: int) -> tuple[int, int, int, int]:
        return cast("tuple[int, int, int, int]", cut.getpixel((x, y)))

    top, bottom = cut.height // 4, cut.height * 3 // 4
    assert pixel(37, top) == (*RED, 255)
    assert pixel(112, top) == (*BLUE, 255)
    assert pixel(187, top)[3] == 0
    assert pixel(262, top) == (*RED, 255)
    assert pixel(37, bottom) == (0, 0, 0, 254)  # 255 - 4 * 32, and twice as strong.


def test_draws_the_four_states_of_a_pin(tmp_path: Path) -> None:
    Image.new("RGBA", (100, 80), (100, 40, 40, 255)).save(tmp_path / "figure.webp", lossless=True)
    draw(tmp_path / "figure.webp", 0.5, "Pin", tmp_path)

    pins = {state: Image.open(tmp_path / f"Pin{state}.png").convert("RGBA") for state in STATES}

    assert {pin.size for pin in pins.values()} == {(400, 400)}
    assert pins["Normal"].getbbox() == (165, 222, 215, 262)  # Half as large, with its feet where the game's pins stand.
    assert pins["Pressed"].getbbox() == (165, 224, 215, 264)
    colours = {state: cast("tuple[int, int, int, int]", pin.getpixel((190, 240))) for state, pin in pins.items()}
    assert colours["Normal"] == (100, 40, 40, 255)
    assert colours["Hover"][0] > 100 > colours["Pressed"][0]
    assert colours["Disabled"][0] == colours["Disabled"][1] == colours["Disabled"][2]
