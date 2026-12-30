"""Makes a campaign with a small book instead of the game's, and reads its files back."""

import gc
import json
import shutil
import struct
from io import BytesIO
from pathlib import Path
from typing import cast

import pytest
from PIL import Image, ImageFont

from ror_missions import install
from ror_missions.book import BAR, BOOK, FONT, GOLD, on_page
from ror_missions.command import main
from ror_missions.cursor import UnreadableError
from ror_missions.documents import campaign_slug
from ror_missions.installed import MARKER
from ror_missions.kept import KEPT, all_missions, one_mission
from ror_missions.mod import RESOURCES, SOUNDS, WIDGETS, campaign_file, game_files
from ror_missions.pins import HUES, LIST, MODE, STATES, painted, recoloured
from ror_missions.screens import screen_of

BOOK_SIZE = (5120, 2160)
TITLE = "Reign of the Hittites"
LETTERS_OF_ANY_SIZE = 10
HITTITE_PINS = ("CampaignIconChariot", "CampaignIconChariotArcherAttack", "CampaignIconScytheChariotIdle")
BLUE, GREEN, SKIN = (20, 40, 220, 255), (20, 220, 20, 255), (200, 150, 110, 255)


def _other_pins() -> set[str]:
    """Name the game's pins of the other campaigns that the tests make."""
    pins = (
        pin
        for slug in ("glory-of-greece", "ave-caesar", "voices-of-babylon", "yamato")
        for pin in screen_of(slug)["missions"]
    )
    return {pin["icon"] for pin in pins if "icon" in pin} - set(HITTITE_PINS)


@pytest.fixture(autouse=True)
def _nothing_stays() -> None:
    """Collect what the test before built. A campaign leaves millions of objects in circles, and all count as one."""
    _ = gc.collect()


@pytest.fixture
def game(tmp_path: Path) -> Path:
    path = tmp_path / "game" / BOOK
    path.parent.mkdir(parents=True)
    Image.new("RGB", BOOK_SIZE, (200, 180, 150)).save(path, pixel_format="DXT1")
    letters = ImageFont.load_default(LETTERS_OF_ANY_SIZE)
    assert isinstance(letters, ImageFont.FreeTypeFont)
    assert isinstance(letters.path, BytesIO)
    font = tmp_path / "game" / FONT
    font.parent.mkdir(parents=True)
    _ = font.write_bytes(letters.path.getvalue())
    (tmp_path / "game" / MODE).mkdir(parents=True)
    entries: list[str] = []
    for name in (f"{pin}{state}" for pin in (*HITTITE_PINS, *_other_pins()) for state in STATES):
        Image.new("RGBA", (4, 4), BLUE).save(tmp_path / "game" / MODE / f"{name}.png")
        entries.append(f'{{"RefName":  "{name}",\n "FileName":  "{name}.png"}}')
    _ = (tmp_path / "game" / LIST).write_text("[" + ",".join(entries) + "]", encoding="utf-8-sig")
    return tmp_path / "game"


def _json(path: Path) -> dict[str, list[dict[str, object]]]:
    return cast("dict[str, list[dict[str, object]]]", json.loads(path.read_text(encoding="utf-8")))


def test_names_the_files_of_the_game_that_a_build_reads(game: Path) -> None:
    read = game_files(TITLE, game)
    pins = [game / MODE / f"{pin}{state}.png" for pin in HITTITE_PINS for state in STATES]
    assert sorted(read) == sorted([game / BOOK, game / FONT, game / LIST, *pins])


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
    materials = {str(each["Material"]): str(each["FileName"]) for each in screen["UserMaterials"][1:]}
    assert set(materials) == {f"{painted(pin, 'green')}{state}" for pin in HITTITE_PINS for state in STATES}
    for name, file in materials.items():
        assert f'"Material": "{name}"' in json.dumps(screen["Widgets"])
        with Image.open(place / file) as pin:
            red, green, blue, seen = cast("tuple[int, int, int, int]", pin.getpixel((1, 1)))
        assert green > 200
        assert max(red, blue) < 40
        assert seen == 255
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


def test_makes_a_campaign_with_pins_of_our_own(game: Path, tmp_path: Path) -> None:
    folder = tmp_path / "made"
    assert main(["campaign", "caesar", str(game), str(folder)]) == 0
    place = folder / "Ave Caesar" / RESOURCES
    screen = _json(place / "Ave Caesar_layout.json")
    materials = {str(each["Material"]): str(each["FileName"]) for each in screen["UserMaterials"][1:]}
    ours = {f"CanticlePinUAllTrireme4Purple{state}" for state in STATES}
    assert ours <= set(materials)
    assert all((place / materials[name]).is_file() for name in materials)
    assert all(f'"Material": "{name}"' in json.dumps(screen["Widgets"]) for name in ours)


def test_makes_the_campaign_of_greece_in_red(game: Path, tmp_path: Path) -> None:
    folder = tmp_path / "made"
    assert main(["campaign", "greece", str(game), str(folder)]) == 0
    mod = folder / "Glory of Greece"
    screen, intro = (_json(mod / RESOURCES / name) for name in ("Glory of Greece_layout.json", "Glory of Greece.json"))
    assert len(screen["Widgets"]) == 1 + 8
    assert len(intro["Scenarios"]) == 8
    for number, shows in enumerate(intro["Scenarios"], start=1):
        slides = json.dumps(shows["IntroSequence"]).count('"String"')
        place = mod / WIDGETS / f"textures/campaign/glory-of-greece/{number}/intro"
        files = [place / f"{each}.png" for each in range(1, slides + 1)]
        assert len({path.read_bytes() for path in files}) == 1  # Each slide has the one picture of its mission.
    painted_ones = [str(each["Material"]) for each in screen["UserMaterials"][1:]]
    assert painted_ones
    assert all("IconRed" in name or "Red" in name for name in painted_ones)
    assert len(list((mod / SOUNDS).glob("canticle_glory_of_greece_*.wem"))) == 16


def test_makes_the_campaign_of_babylon_which_the_install_takes(game: Path, tmp_path: Path) -> None:
    folder = tmp_path / "made"
    assert main(["campaign", "babylon", str(game), str(folder)]) == 0
    intro = _json(folder / "Voices of Babylon" / RESOURCES / "Voices of Babylon.json")
    assert len(intro["Scenarios"]) == 8


def test_makes_the_campaign_of_yamato(game: Path, tmp_path: Path) -> None:
    folder = tmp_path / "made"
    assert main(["campaign", "yamato", str(game), str(folder)]) == 0
    title = "Yamato, Empire of the Rising Sun"
    intro = _json(folder / title / RESOURCES / f"{title}.json")
    assert len(intro["Scenarios"]) == 8


def test_the_install_takes_the_finished_campaigns() -> None:
    finished = {
        campaign_slug(mission.campaign)
        for mission in all_missions(KEPT)
        if screen_of(campaign_slug(mission.campaign)).get("finished", False)
    }
    assert finished == {"reign-of-the-hittites", "ascent-of-egypt", "glory-of-greece", "voices-of-babylon", "yamato"}


@pytest.mark.parametrize(
    ("campaign", "says"), [("hittites", "There is no widgetui"), ("yamato", "There is no widgetui")]
)
def test_writes_nothing_when_something_is_missing(
    campaign: str, says: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["campaign", campaign, str(tmp_path), str(tmp_path / "made")]) == 2
    assert says in capsys.readouterr().err
    assert not (tmp_path / "made").exists()


def test_installs_a_real_build_that_says_whose_it_is(
    game: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(install, "game_runs", lambda: False)
    profile = tmp_path / "Age of Empires 2 DE" / "111"
    profile.mkdir(parents=True)
    assert main(["campaign", "hittites", str(game), str(tmp_path / "made")]) == 0
    assert not list((tmp_path / "made").rglob(MARKER))
    mod = profile / "mods" / "local" / TITLE
    _ = shutil.copytree(tmp_path / "made" / TITLE, mod)  # As somebody who unpacks a zip of it by hand.
    assert main(["install", "--only", "hittites", "--profile", str(profile), "--game", str(game)]) == 0
    assert (mod / MARKER).is_file()
    info = cast("dict[str, str]", json.loads((mod / "info.json").read_text(encoding="utf-8")))
    assert info["Author"] == "techstyles"
    assert "github.com/h-strydom/techstyles-canticle" in info["Description"]
    assert "Game Content Usage Rules" in info["Description"]
    assert (mod / RESOURCES / f"{TITLE}.aoe2campaign").is_file()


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


def test_every_campaign_has_a_colour_and_a_pin_for_each_mission() -> None:
    missions = all_missions(KEPT)
    for slug in {campaign_slug(mission.campaign) for mission in missions}:
        screen = screen_of(slug)
        assert screen["colour"] in {"blue", "grey", *HUES}
        assert len(screen["missions"]) == sum(campaign_slug(mission.campaign) == slug for mission in missions)
        assert all(("icon" in pin) != ("sprite" in pin) for pin in screen["missions"])


def test_only_the_blue_of_a_pin_changes() -> None:
    pin = Image.new("RGBA", (3, 1))
    for x, colour in enumerate((BLUE, SKIN, (0, 0, 255, 90))):
        pin.putpixel((x, 0), colour)
    grey, green = recoloured(pin, "grey"), recoloured(pin, "green")
    assert green.getpixel((1, 0)) == pytest.approx(SKIN, abs=3)
    assert green.getpixel((0, 0)) == pytest.approx(GREEN, abs=25)
    red, middle, blue, _ = cast("tuple[int, int, int, int]", grey.getpixel((0, 0)))
    assert red == middle == blue
    assert cast("tuple[int, int, int, int]", green.getpixel((2, 0)))[3] == 90  # What shines through still does.
