import zlib
from dataclasses import replace
from pathlib import Path

import pytest
from made_up import AI, Invented, Person, install, mission_file

from ror_missions.campaigns import campaign_files, missions_in
from ror_missions.cursor import LONGEST_NAME, Cursor, UnreadableError
from ror_missions.kept import one_mission
from ror_missions.originals import LARGEST_MISSION, read


def test_reads_players_objects_map_and_victory(raid: Invented) -> None:
    original = read(mission_file(raid))
    you, other = original.players
    assert (original.width, original.height, original.terrain) == (10, 8, bytes(76) + b"\1" * 4)
    assert original.victory == {
        **{"conquest": 1, "ruins": 0, "artifacts": 0, "discoveries": 0, "exploration": 0, "gold": 0},
        **{"all conditions": 0, "mode": 4},
    }
    assert (you.number, you.name, you.human, you.civilization, you.age) == (1, "Tribe", True, 6, "Stone Age")
    assert (you.food, you.wood, you.gold, you.stone, you.population) == (200, 150, 0, 100, 50)
    assert you.switched_off == ("Iron Age", "Wonder")
    assert (you.stances[1], other.stances[0], other.age, other.human) == (3, 3, "Bronze Age", False)
    assert [(each.id, each.kind, each.x, each.y) for each in you.objects] == [(1, 125, 1.5, 2.5)]
    assert len(other.objects) == 10
    assert [each.kind for each in original.neutral] == [59, 9999]
    bring, defeat = you.conditions
    assert (bring.kind, bring.area, bring.moved) == ("bring to an area", (1, 2, 3, 4), 5)
    assert (defeat.kind, defeat.player) == ("defeat a player", 2)


def test_never_decodes_the_ai(raid: Invented, monkeypatch: pytest.MonkeyPatch) -> None:
    taken: list[bytes] = []
    take = Cursor.take

    def watched(cursor: Cursor, length: int) -> bytes:
        found = take(cursor, length)
        taken.append(found)
        return found

    monkeypatch.setattr(Cursor, "take", watched)
    original = read(mission_file(raid))
    assert mission_file(raid) != mission_file(replace(raid, ai=b""))
    assert not any(b"SECRET" in each or AI[:3] in each for each in taken)
    assert "SECRET" not in repr(original)
    assert original == read(mission_file(replace(raid, ai=b"")))


@pytest.mark.parametrize(
    ("wrong", "message"),
    [
        ({"version": 3.2}, "version 3.200"),
        ({"picture": 1}, "picture"),
        ({"separator": b"abcd"}, "separator before the rules"),
        ({"size": (0, 5)}, "0 by 5"),
        ({"neutral": [(7, 59, 99.0, 1.0)]}, "Object 7 stands outside"),
        ({"condition_places": 4}, "counts 4 owners"),
        ({"owners": 0}, "counts 0 owners"),
        ({"neutral": [(7, 59, float("nan"), 1.0)]}, "not finite"),
        ({"people": [Person("A", wishes=[(4, 0, 0, (float("inf"), 0, 0, 0), 0, 0, 0, 0)])]}, "not finite"),
        ({"behind": b"more"}, "4 bytes are left behind the packed part"),
        ({"after": b"more"}, "4 bytes are left"),
        ({"people": [Person("A", age=9)]}, "age 9"),
        ({"people": [Person("A", wishes=[(44, 0, 0, (0, 0, 0, 0), 0, 0, 0, 0)])]}, "condition 44"),
        ({"people": [Person(str(number)) for number in range(9)]}, "no place on the map"),
    ],
)
def test_refuses_a_form_that_it_does_not_know(raid: Invented, wrong: dict[str, object], message: str) -> None:
    changed = Invented(**{**vars(raid), **wrong})  # pyright: ignore[reportArgumentType] each case gives one field
    with pytest.raises(UnreadableError, match=message):
        _ = read(mission_file(changed))


def test_refuses_a_damaged_file(raid: Invented) -> None:
    whole = mission_file(raid)
    with pytest.raises(UnreadableError, match="damaged"):
        _ = read(whole[: 8 + int.from_bytes(whole[4:8], "little")] + b"\xff" * 40)
    with pytest.raises(UnreadableError, match="ends too early"):
        _ = read(whole[: len(whole) // 2])


def test_stops_unpacking_a_file_that_grows_too_large() -> None:
    packer = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    bomb = b"1.21" + bytes(4) + packer.compress(bytes(LARGEST_MISSION + 1)) + packer.flush()
    assert len(bomb) < 100_000
    with pytest.raises(UnreadableError, match="more than"):
        _ = read(bomb)


@pytest.mark.parametrize("length", [LONGEST_NAME, LONGEST_NAME + 1, 300, 500, 2000, 65535])
def test_a_damaged_length_never_makes_the_ai_a_name(raid: Invented, length: int) -> None:
    """The last name stands closest to the AI. Only names become text, so their bytes are what matters."""
    last = replace(raid, people=[*raid.people, *(Person("") for _ in range(13)), Person("LAST")])
    whole = mission_file(last)
    start = 8 + int.from_bytes(whole[4:8], "little")
    body = zlib.decompress(whole[start:], -zlib.MAX_WBITS)
    at = body.index(b"LAST") - 2
    cursor = Cursor(body[:at] + length.to_bytes(2, "little") + body[at + 2 :])
    cursor.skip(at - 2)
    if length > LONGEST_NAME:
        with pytest.raises(UnreadableError, match=f"{length} bytes"):
            _ = cursor.name()
    else:
        _ = cursor.name()
        assert cursor.place < body.index(AI)


def test_finds_campaigns_in_the_order_of_the_game(installation: Path) -> None:
    files = campaign_files(installation)
    assert [path.stem for path in files] == ["2 The Raids", "10 The Late Raids"]
    assert [(each.campaign, each.number) for each in missions_in(files[0])] == [("The Raids", 1), ("The Raids", 2)]
    assert one_mission(installation, "late", 1).campaign == "The Late Raids"


def test_says_what_there_is(installation: Path, tmp_path: Path) -> None:
    with pytest.raises(UnreadableError, match="These fit: The Raids, The Late Raids"):
        _ = one_mission(installation, "raids", 1)
    with pytest.raises(UnreadableError, match="There are: The Raids, The Late Raids"):
        _ = one_mission(installation, "peace", 1)
    with pytest.raises(UnreadableError, match="no mission 5"):
        _ = one_mission(installation, "late", 5)
    with pytest.raises(UnreadableError, match=r"no \.aoecpn files"):
        _ = campaign_files(tmp_path / "empty")


def test_refuses_a_campaign_that_is_cut_off(raid: Invented, tmp_path: Path) -> None:
    (path,) = campaign_files(install(tmp_path / "cut", {"1 Cut": [mission_file(raid)]}))
    _ = path.write_bytes(path.read_bytes()[:-10])
    with pytest.raises(UnreadableError, match="behind the end"):
        _ = list(missions_in(path))
    _ = path.write_bytes(b"9.99")
    with pytest.raises(UnreadableError, match="campaign of version"):
        _ = list(missions_in(path))
