"""Makes a campaign with a small book instead of the game's, and reads its files back."""

import json
import struct
from io import BytesIO
from pathlib import Path
from typing import cast

import pytest
from PIL import Image, ImageFont

from ror_missions.book import BAR, BOOK, FONT, GOLD, on_page
from ror_missions.command import main
from ror_missions.cursor import UnreadableError
from ror_missions.kept import KEPT, one_mission
from ror_missions.mod import RESOURCES, SOUNDS, WIDGETS, campaign_file, screen_of

BOOK_SIZE = (5120, 2160)
TITLE = "Reign of the Hittites"
LETTERS_OF_ANY_SIZE = 10


@pytest.fixture
def game(tmp_path: Path) -> Path:
    path = tmp_path / "game" / BOOK
    path.parent.mkdir(parents=True)
    Image.new("RGB", BOOK_SIZE, (200, 180, 150)).save(path)
    letters = ImageFont.load_default(LETTERS_OF_ANY_SIZE)
    assert isinstance(letters, ImageFont.FreeTypeFont)
    assert isinstance(letters.path, BytesIO)
    font = tmp_path / "game" / FONT
    font.parent.mkdir(parents=True)
    _ = font.write_bytes(letters.path.getvalue())
    return tmp_path / "game"


def _json(path: Path) -> dict[str, list[dict[str, object]]]:
    return cast("dict[str, list[dict[str, object]]]", json.loads(path.read_text(encoding="utf-8")))


def test_makes_the_campaign_of_the_hittites(game: Path, tmp_path: Path) -> None:
    folder = tmp_path / "made"
    assert main(["campaign", "hittites", str(game), str(folder)]) == 0
    place, widgets = folder / TITLE / RESOURCES, folder / TITLE / WIDGETS
    content = (place / f"{TITLE}.aoe2campaign").read_bytes()
    scenarios = [path.read_bytes() for path in sorted((folder / "scenarios").glob("*.aoe2scenario"))]
    assert len(scenarios) == 3
    assert content.endswith(b"".join(scenarios))
    screen, intro = _json(place / f"{TITLE}_layout.json"), _json(place / f"{TITLE}.json")
    with Image.open(place / str(screen["UserMaterials"][0]["FileName"])) as drawn:
        assert drawn.size == BOOK_SIZE
        assert drawn.getpixel((100, 100)) == drawn.getpixel((5000, 2100))  # The map is on the page, and nowhere else.
        assert drawn.getpixel((2700, 1000)) != drawn.getpixel((100, 100))
    assert len(screen["Widgets"]) == 1 + 3
    assert len(intro["Scenarios"]) == 3
    for number in (1, 2, 3):
        text = json.dumps(intro["Scenarios"][number - 1])
        picture = f"textures/campaign/reign-of-the-hittites/{number}/intro/%d.png"
        assert picture in text
        with Image.open(widgets / picture.replace("%d", "1")) as slide:
            x, y = BAR
            bar = slide.convert("RGB").crop((x - 300, y - 30, x + 300, y + 30))
            assert GOLD in {colour for _, colour in bar.getcolors(bar.width * bar.height) or []}  # The title.
        for which in ("intro", "victory"):
            sound = f"canticle_reign_of_the_hittites_{number}_{which}"
            assert f'"Sound": "{sound}"' in text
            assert (folder / TITLE / SOUNDS / f"{sound}.wem").is_file()
    assert "Hattusa" in json.dumps(intro) or "Hittite" in json.dumps(intro)
    assert main(["campaign", "hittites", str(game), str(folder)]) == 2


@pytest.mark.parametrize(("campaign", "says"), [("hittites", "There is no widgetui"), ("babylon", "how the screen of")])
def test_writes_nothing_when_something_is_missing(
    campaign: str, says: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["campaign", campaign, str(tmp_path), str(tmp_path / "made")]) == 2
    assert says in capsys.readouterr().err
    assert not (tmp_path / "made").exists()


def test_the_list_of_a_campaign_file_points_at_its_scenarios() -> None:
    parts = [("1. One", b"first"), ("2. Two", b"the second")]
    content = campaign_file("A Name", parts)
    version, sets, data_set = struct.unpack_from("<4sii", content)
    assert (version, sets, data_set) == (b"2.00", 1, 11)
    assert content[12 : 12 + 256].rstrip(b"\0") == b"A Name"
    place = 12 + 256
    assert struct.unpack_from("<i", content, place) == (2,)
    place += 4
    for title, scenario in parts:
        size, start = struct.unpack_from("<ii", content, place)
        place += 8
        assert content[start : start + size] == scenario
        for text in (title, f"{title}.aoe2scenario"):
            mark, length = struct.unpack_from("<HH", content, place)
            assert (mark, content[place + 4 : place + 4 + length]) == (0x0A60, text.encode())
            place += 4 + length


def test_the_corners_of_the_map_are_those_of_the_page() -> None:
    size = (1511, 850)
    assert on_page((0, 0), size) == pytest.approx((2032 - 640, 160))
    assert on_page(size, size) == pytest.approx((3616 - 640, 2096))


def test_every_pin_lies_on_the_screen() -> None:
    screen = screen_of("reign-of-the-hittites")
    for pin in screen["missions"]:
        x, y = on_page((pin["at"][0], pin["at"][1]), (1511, 850))
        assert 0 < x < 3840
        assert 0 < y < 2160
    with pytest.raises(UnreadableError, match="how the screen of nowhere looks"):
        _ = screen_of("nowhere")
    assert one_mission(KEPT, "hittites", screen["map"]).number == screen["map"]
