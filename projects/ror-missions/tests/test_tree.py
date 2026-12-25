"""The tree in original_tree.json, and the reader that makes it, on a data file of our own."""

import struct
import zlib
from pathlib import Path

import pytest
from made_up import text

from ror_missions.command import main
from ror_missions.cursor import UnreadableError
from ror_missions.names import civilization_name
from ror_missions.tree import AGES, BUILDINGS, our_tree, reach, trunks
from ror_missions.tree_file import DATA, STANDS, TEXTS, read_tree

README = Path(__file__).parents[1] / "rules" / "README.md"
LAST = len(AGES) - 1
FILLED = 120

type Made = tuple[tuple[int, ...], int, int, int]  # What it needs, where, its name, its effect.


def _technology(needs: tuple[int, ...], place: int, name: int, effect: int) -> bytes:
    four = (*needs, -1, -1, -1, -1)[:4]
    head = struct.pack("<4h", *four) + bytes(15)
    tail = struct.pack("<hhHHhhhhb3i", len(needs), place, name, 0, 0, effect, 0, 0, 0, 0, 0, 0)
    return head + tail + text("old name")


def _effect(name: str, commands: list[tuple[int, int, int, int, float]]) -> bytes:
    return text(name) + struct.pack("<H", len(commands)) + b"".join(struct.pack("<Bhhhf", *each) for each in commands)


def _data(peoples: int = 16) -> bytes:
    """A game where the Dock gives a boat, and one technology of the Dock gives a second one."""
    made: dict[int, Made] = {0: ((), -1, 0, 0), 1: ((0,), 45, 7001, 1), 2: ((1, 5), -1, 0, 2)}
    old = {0: "Carthage", 1: "Palmyra"}
    names = {"Carthaginian": old[0], "Palmyran": old[1]}
    effects = [
        _effect("first", [(2, 13, 1, -1, 0.0)]),
        _effect("second", [(3, 13, 17, -1, 0.0), (2, 9999, 1, -1, 0.0)]),
        _effect("third", [(2, 109, 1, -1, 0.0)]),
        *(
            _effect(f"{names.get(people, people)} Tech. Tree", [(102, -1, -1, -1, 1.0), (102, -1, -1, -1, 60.0)])
            for people in map(civilization_name, range(1, peoples + 1))
        ),
    ]
    effects += [_effect("", [])] * (FILLED - len(effects))
    technologies = [_technology(*made.get(number, ((), -1, 0, -1))) for number in range(FILLED)]
    whole = [bytes(40), text("a unit"), struct.pack("<I", FILLED), *effects, bytes(9), text("another unit")]
    return b"".join([*whole, struct.pack("<H", FILLED), *technologies])


def _game(folder: Path, data: bytes) -> Path:
    packer = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    for name, content in ((DATA, packer.compress(data) + packer.flush()), (TEXTS, b'7001, "Our Boat"\n// "x"\n')):
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        _ = (folder / name).write_bytes(content)
    return folder


def test_reads_the_tree_of_a_data_file(tmp_path: Path) -> None:
    tree = read_tree(_game(tmp_path, _data()))
    assert tree.steps[0].stands == "Dock"
    assert tree.steps[0].gives == ("Fishing Boat",)
    boat = tree.steps[1]
    assert (boat.name, boat.place, boat.needs, boat.enough) == ("Our Boat", "Dock", (0,), 1)
    assert len(boat.gives) == 1
    assert tree.steps[2].gives == ("Town Center",)
    assert tree.steps[5].name == ""
    assert set(STANDS) <= set(tree.steps)
    assert tree.lacking["Palmyran"] == (1,)


@pytest.mark.parametrize(
    ("data", "said"),
    [
        (_data(peoples=3), "has no tree for"),
        (_data()[:-1], "no list of technologies"),
        (_data().replace(text("third"), b"wrong"), "no list of effects"),
        (b"", "no list of technologies"),
    ],
    ids=["peoples", "cut", "effects", "empty"],
)
def test_refuses_a_data_file_of_another_form(tmp_path: Path, data: bytes, said: str) -> None:
    with pytest.raises(UnreadableError, match=said):
        _ = read_tree(_game(tmp_path, data))


def test_refuses_a_damaged_data_file(tmp_path: Path) -> None:
    _ = _game(tmp_path, _data())
    _ = (tmp_path / DATA).write_bytes(b"\xff" * 50)
    with pytest.raises(UnreadableError, match="is damaged"):
        _ = read_tree(tmp_path)


def test_the_command_writes_and_checks_the_tree(tmp_path: Path) -> None:
    target = tmp_path / "original_tree.json"
    command = ["tree", str(_game(tmp_path, _data())), str(target)]
    assert main([*command, "--check"]) == 2
    assert not target.exists()
    assert main(command) == 0
    assert main([*command, "--check"]) == 0


@pytest.mark.parametrize(
    ("building", "gone"),
    [
        ("Granary", {"Market", "Watch Tower", "Small Wall"}),
        ("Market", {"Temple", "Government Center", "Farm", "Chariot", "Helepolis", "Heavy Catapult"}),
        ("Barracks", {"Archery Range", "Stable", "Siege Workshop", "Academy"}),
        ("Archery Range", {"Siege Workshop"}),
        ("Stable", {"Academy"}),
        ("Temple", {"Legion"}),
        ("Government Center", {"Town Center", "Centurion", "Ballista Tower", "Juggernaught", "Scythe Chariot"}),
        ("Storage Pit", {"Cataphract", "Heavy Horse Archer", "Armored Elephant"}),
        ("Wonder", set[str]()),
    ],
)
def test_a_building_takes_along_what_hangs_on_it(building: str, gone: set[str]) -> None:
    lost = reach("", LAST).without(reach("", LAST, [building]), [building])
    assert gone <= {name for kind in lost for name in kind}
    assert gone or not any(lost)


def test_counts_the_buildings_that_an_age_needs() -> None:
    assert reach("", 0).age == LAST
    assert reach("", 0, ["Barracks"]).age == AGES.index("Tool Age")
    assert reach("", 0, ["Bronze Age"]).age == AGES.index("Tool Age")
    assert reach("", 0, ["Town Center"]).age == 0


def test_a_standing_building_works_and_a_people_lacks_its_own() -> None:
    assert "Market" not in reach("", LAST, ["Granary"]).things[0]
    assert "Temple" in reach("", LAST, ["Market"], ["Market"]).things[0]
    assert "Market" not in reach("", LAST, ["Market"], ["Market"]).things[0]
    assert "Chariot" in reach("Egyptian", LAST).things[1]
    assert "Chariot" not in reach("Greek", LAST).things[1]


def test_the_table_of_the_rules_comes_from_the_tree() -> None:
    assert "\n".join(trunks()) in README.read_text(encoding="utf-8")
    assert set(BUILDINGS) <= {thing for step in our_tree().steps.values() for thing in step.gives}
