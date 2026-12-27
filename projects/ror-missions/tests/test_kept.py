"""Keeps invented missions, texts, pictures and voices, and builds a mission from what was kept."""

import hashlib
import json
import struct
from collections.abc import Callable
from io import BytesIO
from pathlib import Path
from typing import cast

import lz4.block  # pyright: ignore[reportMissingTypeStubs] it has none
import pytest
from made_up import AI, Invented, campaign_file, mission_file
from PIL import Image

from ror_missions.campaigns import Mission
from ror_missions.comfort import Comfort, switched_on
from ror_missions.command import main
from ror_missions.cursor import UnreadableError
from ror_missions.kept import KEPT, all_missions, as_text, checksum, from_text, load, one_mission
from ror_missions.layout import convert, short_name, triggers_of
from ror_missions.objectives import goal_lines
from ror_missions.original_files import kept_texts, needed
from ror_missions.originals import read
from ror_missions.sprites import Sprites
from scenarios.library import opened

RED, BLUE, HALF = b"\0\0\xff\xff", b"\xff\0\0\xff", b"\0\xff\0\x80"  # Blue, green, red and how solid.


def _sprites(rows: list[bytes], width: int, count: int = 1, *, form: int = 7, left: int = 0) -> bytes:
    """Make a file in which every picture has the same rows. A row is its orders without the end."""
    table = 32
    outline = table + 32 * count
    orders = outline + 4 * len(rows)
    start = orders + 4 * len(rows)
    places, body = b"", b""
    for row in rows:
        places += struct.pack("<I", start + len(body))
        body += row + b"\x0f"
    head = b"4.0X" + struct.pack("<HHHHIII", count, 0, 1, count, 0, table, 0)
    entry = struct.pack("<IIIIiiii", orders, outline, 0, form, width, len(rows), 0, 0)
    edges = struct.pack("<HH", left, 0) * (len(rows) - 1) + struct.pack("<HH", 0x8000, 0)
    return head.ljust(table, b"\0") + entry * count + edges + places + body


def _colours(picture: Image.Image) -> list[tuple[int, ...]]:
    raw = picture.tobytes()
    return [tuple(raw[place : place + 4]) for place in range(0, len(raw), 4)]


ROWS = [
    b"\x08" + RED + BLUE + b"\x09" + b"\x04" + RED,  # Two points, two empty ones, and one more.
    b"\x37" + BLUE + b"\x9e\x02" + HALF * 2,  # One colour three times, and two half solid ones.
    b"\x07\x04" + RED + b"\x01\x01",  # The same with the number behind it.
    b"\x02\x03" + RED * 3 + b"\x03\x02",
    b"",  # An empty row.
]


@pytest.mark.parametrize("packed", [False, True])
def test_reads_a_picture(*, packed: bool) -> None:
    content = _sprites(ROWS, 5)
    if packed:
        pack = cast("Callable[[bytes], bytes]", lz4.block.compress)
        content = b"4.2P" + pack(content)  # It puts the length in front.
    sprites = Sprites(content)
    assert sprites.count == 1
    red, blue, half, none = (255, 0, 0, 255), (0, 0, 255, 255), (0, 255, 0, 128), (0, 0, 0, 0)
    assert _colours(sprites.picture(0)) == [
        *(red, blue, none, none, red),
        *(blue, blue, blue, half, half),
        *(red, red, red, red, none),
        *(red, red, red, none, none),
        *(none,) * 5,
    ]


def test_a_row_begins_where_its_edge_says() -> None:
    picture = Sprites(_sprites([b"\x04" + RED, b""], 3, left=2)).picture(0)
    assert _colours(picture)[2] == (255, 0, 0, 255)


def test_refuses_another_kind_of_picture() -> None:
    with pytest.raises(UnreadableError, match="no picture file"):
        _ = Sprites(b"2.0N")
    with pytest.raises(UnreadableError, match="no picture 1, only 1"):
        _ = Sprites(_sprites(ROWS, 5)).picture(1)
    with pytest.raises(UnreadableError, match="has a palette"):
        _ = Sprites(_sprites(ROWS, 5, form=0)).picture(0)
    with pytest.raises(UnreadableError, match="order 0xb"):
        _ = Sprites(_sprites([b"\x0b", b""], 5)).picture(0)


# Missions as text


def _mission(raid: Invented) -> Mission:
    return Mission("The Raids", 1, "Ōkuni's Raid", mission_file(raid))


def test_a_mission_comes_back_with_everything(raid: Invented) -> None:
    raid.neutral.append((7, 59, 1.1, 2.7))  # Numbers that four bytes hold only roughly.
    mission = _mission(raid)
    text = as_text(mission)
    kept, original = from_text(text)
    assert original == read(mission.content)
    assert load(kept) == load(mission) == original
    assert checksum(kept) == checksum(mission) == hashlib.sha256(mission.content).hexdigest()
    assert (kept.campaign, kept.number, kept.title) == ("The Raids", 1, "Ōkuni's Raid")
    assert "1.1," in text


def test_nobody_can_change_a_mission_that_all_callers_share(raid: Invented) -> None:
    _, original = from_text(as_text(_mission(raid)))
    with pytest.raises(TypeError):
        original.victory["mode"] = 1  # pyright: ignore[reportIndexIssue] the point of the test


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ('{"campaign"', '{"plan":"x","campaign"', "other words"),
        ('{"number":1,\n"name"', '{"plan":"x",\n"number":1,\n"name"', "A player has other words"),
        ('{"campaign"', "", "no JSON"),
    ],
)
def test_a_mission_holds_nothing_else(raid: Invented, old: str, new: str, problem: str) -> None:
    text = as_text(_mission(raid))
    assert old in text
    with pytest.raises(UnreadableError, match=problem):
        _ = from_text(text.replace(old, new, 1))


# The whole folder


@pytest.fixture
def game(installation: Path, raid: Invented) -> Path:
    """Add what `keep` needs to the invented installation. All its missions name the texts 7."""
    raid.size = (10, 10)
    square = mission_file(raid)
    campaigns = {"2 The Raids": 2, "10 The Late Raids": 1}
    for name, count in campaigns.items():
        path = installation / "Content" / "Campaigns" / f"{name}.aoecpn"
        _ = path.write_bytes(campaign_file([square] * count))
    voices = installation / "Content" / "Voice Over" / "en"
    voices.mkdir(parents=True)
    _ = (voices / "7.mp3").write_bytes(b"a voice")
    texts = installation / "Data" / "Localization" / "en"
    texts.mkdir(parents=True)
    lines = ['1,"The Raids"', '2,"Go\\nand \\"raid\\""', '7,"Do it"', '8,"Nobody needs this"', "no text"]
    _ = (texts / "strings.txt").write_text("\ufeff" + "\r\n".join(lines), encoding="utf-8")
    listed = [
        {
            "filename": name,
            **{"title_id": 1, "desc_id": 2, "victorydesc_id": 7},
            **{"fileimage": f"maps{count}", "illustration": 0, "victorybackdropimage": "won"},
        }
        for name, count in campaigns.items()
    ]
    _ = (installation / "Data" / "campaigns.json").write_text(json.dumps({"campaigns": listed}), encoding="utf-8")
    pictures = installation / "Assets" / "UI"
    for path, many in {
        "images/maps/maps2.SLP": 6,
        "images/maps/maps1.SLP": 3,
        "images/campaignillustrations.SLP": 3,
        "backdrops/campaigns/won.SLP": 3,
        "backdrops/backgroundcampaign.SLP": 3,
        "backdrops/scenariomapborder.slp": 3,
    }.items():
        (pictures / path).parent.mkdir(parents=True, exist_ok=True)
        _ = (pictures / path).write_bytes(_sprites(ROWS, 5, many))
    return installation


def test_keeps_what_the_missions_need_and_no_ai(game: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = tmp_path / "kept"
    assert main(["keep", str(game), str(folder)]) == 0
    assert "15 files" in capsys.readouterr().out
    assert sorted(str(path.relative_to(folder).as_posix()) for path in folder.rglob("*.*")) == [
        "campaigns.json",
        *("campaigns/the-late-raids.webp", "campaigns/the-raids.webp"),
        *("maps/the-late-raids-1.webp", "maps/the-raids-1.webp", "maps/the-raids-2.webp"),
        *("missions/the-late-raids-1.json", "missions/the-raids-1.json", "missions/the-raids-2.json"),
        *("screen/frame.webp", "screen/paper.webp", "texts.json"),
        *("victories/the-late-raids.webp", "victories/the-raids.webp", "voices/7.mp3"),
    ]
    for path in folder.rglob("*.*"):
        assert b"SECRET" not in path.read_bytes()
        assert AI not in path.read_bytes()
    assert kept_texts(folder) == {1: "The Raids", 2: 'Go\nand "raid"', 7: "Do it"}
    with Image.open(BytesIO((folder / "maps" / "the-raids-2.webp").read_bytes())) as picture:
        assert picture.size == (5, 5)


def test_builds_the_same_from_the_game_and_from_the_folder(game: Path, tmp_path: Path) -> None:
    folder = tmp_path / "kept"
    assert main(["keep", str(game), str(folder)]) == 0
    assert [(each.campaign, each.number) for each in all_missions(folder)] == [
        ("The Raids", 1),
        ("The Raids", 2),
        ("The Late Raids", 1),
    ]
    for source, target in ((game, tmp_path / "a"), (folder, tmp_path / "b")):
        mission = one_mission(source, "late", 1)
        assert mission.title == "Raid No. 1"
        assert main(["list", "--from", str(source)]) == 0
        # The invented mission holds a kind that nobody knows, so it only loads.
        assert main(["convert", "--from", str(source), str(target)]) == 2
    assert load(one_mission(folder, "late", 1)) == load(one_mission(game, "late", 1))


def test_names_what_the_game_lacks(game: Path) -> None:
    pictures = game / "Assets" / "UI" / "images" / "maps"
    _ = (pictures / "maps2.SLP").write_bytes(_sprites(ROWS, 5, 5))
    with pytest.raises(UnreadableError, match="5 pictures for 2 missions"):
        _ = list(needed(game))
    (pictures / "maps2.SLP").unlink()
    with pytest.raises(UnreadableError, match=r"no maps2\.slp"):
        _ = list(needed(game))
    texts = game / "Data" / "Localization" / "en" / "strings.txt"
    _ = texts.write_text('1,"x"\n', encoding="utf-8")
    with pytest.raises(UnreadableError, match="no text 7"):
        _ = list(needed(game))
    texts.unlink()
    assert kept_texts(game) == {}


def test_the_goals_of_every_mission_are_on_the_screen() -> None:
    texts = kept_texts(KEPT)
    found = {
        short_name(mission): "\n".join(goal_lines(texts[load(mission).messages[0]])) for mission in all_missions(KEPT)
    }
    assert all(0 < len(goals) < 300 for goals in found.values())
    assert found["reign-of-the-hittites-2"].startswith("• Capture the Babylonian War Chest")
    assert found["ascent-of-egypt-4"].splitlines()[0] == "Advance to the Tool Age. To do this you must:"
    assert goal_lines("A story without any.") == []  # Nothing to show.


def test_the_scenario_shows_the_goals_from_its_first_text(raid: Invented, tmp_path: Path) -> None:
    raid.size, raid.neutral = (10, 10), []
    raid.people[1].wishes, raid.people[1].objects = [], [(5, 108, 6.5, 6.5)]
    path = convert(_mission(raid), tmp_path / "out", Comfort(), {7: "Long ago.\n\nObjectives:\n• Win.\n\nFOOD\nEat."})
    (shown,) = (each for each in opened(path).trigger_manager.triggers if each.display_as_objective)
    assert (shown.description, bool(shown.display_on_screen), bool(shown.enabled)) == ("• Win.", True, True)


def test_the_scenario_tells_what_the_original_told(raid: Invented, tmp_path: Path) -> None:
    raid.size, raid.neutral = (10, 10), []
    raid.people[1].wishes, raid.people[1].objects = [], [(5, 108, 6.5, 6.5)]
    path = convert(_mission(raid), tmp_path / "out", Comfort(), {7: "Do it"})
    told = opened(path).message_manager
    assert (told.instructions, told.hints, told.victory, told.loss, told.history) == ("Do it",) * 5


# The real missions, which the repository holds

RULES = Path(__file__).parents[1] / "rules"


def test_the_documents_say_what_the_missions_hold(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["rules", str(RULES), "--check"]) == 0
    assert "61 documents, 0 problems" in capsys.readouterr().out


def test_every_mission_has_its_texts_voices_and_map() -> None:
    texts = kept_texts(KEPT)
    for mission in all_missions(KEPT):
        messages = load(mission).messages
        assert all(texts[number] for number in messages)
        assert all((KEPT / "voices" / f"{messages[which]}.mp3").is_file() for which in (0, 2))
        assert (KEPT / "maps" / f"{short_name(mission)}.webp").is_file()


def test_every_mission_can_end() -> None:
    comfort = switched_on()
    for mission in all_missions(KEPT):
        assert triggers_of(load(mission), short_name(mission), comfort) > 0
