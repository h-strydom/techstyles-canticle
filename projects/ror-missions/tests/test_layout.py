"""Converts missions of our own, and reads the files back without the library that wrote them."""

import json
import math
import re
from dataclasses import replace
from importlib.resources import files
from pathlib import Path
from typing import cast

import pytest
from made_up import Invented, Person, mission_file

from ror_missions.campaigns import Mission
from ror_missions.comfort import Comfort, switched_on
from ror_missions.compare import Comparison
from ror_missions.compare import compare as compare_all
from ror_missions.conversion import left_out, new_direction, new_object, object_change, pictures
from ror_missions.cursor import UnreadableError
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import convert, laid_out, short_name, wanted
from ror_missions.originals import Original, read
from ror_missions.reach import footprint
from ror_missions.rocks import looks
from ror_missions.undergrowth import left_bare
from ror_missions.written import Written, read_written
from scenarios.library import opened, saved


@pytest.fixture
def valley() -> Invented:
    """A square map with things that turn, stand on a slope, share a place and have no counterpart."""
    you = Person("Tribe", human=True, civilization=6, age=1, enemies=(2,), off=(3, 13, 15), objects=[(1, 83, 1.5, 2.5)])
    other = Person(
        "Ōkuni", civilization=13, age=3, enemies=(1,), stock=(1, 2, 3, 4, 75), objects=[(5, 281, 0.25, 9.75)]
    )
    bushes = [(20, 59, 4.0, 4.0), (21, 59, 4.0, 4.0), (22, 80, 3.5, 3.5), (23, 365, 8.125, 1.0), (24, 184, 9.99, 9.99)]
    return Invented([you, other], neutral=bushes, size=(10, 10))


def _made(invented: Invented, folder: Path, comfort: Comfort | None = None) -> tuple[Original, Written, Path]:
    mission = Mission("The Raids: Part One", 2, "A Raid", mission_file(invented))
    path = convert(mission, folder, comfort or Comfort())
    return wanted(read(mission.content), short_name(mission), Comfort()), read_written(path), path


def compare(original: Original, written: Written) -> Comparison:
    """Compare with a mission that has one way to end."""
    return compare_all(original, written, 1)


def test_every_tile_object_and_player_comes_over(valley: Invented, tmp_path: Path) -> None:
    original, written, path = _made(valley, tmp_path / "out")
    assert path.name == "the-raids-part-one-2.aoe2scenario"
    found = compare(original, written)
    assert found.wrong == []
    assert (found.tiles, found.kept) == (100, 6)
    assert list(found.left_out) == ["object Shallows is left out: Return of Rome has shallows only as terrain"]
    assert sorted(found.substitutes) == [
        "object Rock 06 is SEA_ROCKS_2: rocks of the beach, which lie flat and do not block",
        "object Tree Elm (Forest) is TREE_OAK_FOREST: chosen by its name, no picture compared yet",
    ]


def test_places_and_players_in_plain_numbers(valley: Invented, tmp_path: Path) -> None:
    """Says the result by hand, because the comparison uses the same table as the conversion."""
    _, written, _ = _made(valley, tmp_path)
    assert [(each.owner, each.kind, each.x, each.y) for each in written.objects] == [
        (0, 59, 4.5, 4.5),
        (0, 59, 4.5, 4.5),
        (0, 411, 8.5, 1.5),  # A tree goes to the middle of its square. The rock blocks nothing and stays.
        (0, 396, pytest.approx(9.99), pytest.approx(9.99)),
        (1, 83, 1.5, 2.5),
        (2, new_object(281), 0.25, 9.75),
    ]
    assert (written.terrain, written.heights) == (bytes(96) + b"\1" * 4, b"\1" * 96 + bytes(4))
    you, other = written.players
    assert (you.name, you.human, you.civilization, you.age, you.population) == ("Tribe", True, "HITTITE-CIV", 1, 50)
    assert (you.stock, you.without_buildings, you.without_technologies) == (
        (200, 150, 0, 100),
        (12, 20, 132, 498, 276),
        (103,),
    )
    assert (other.name, other.human, other.civilization) == ("Ōkuni", False, "ROMAN-CIV")
    assert (other.stock, other.population, other.age) == ((1, 2, 3, 4), 75, 3)
    assert (you.stances[1], other.stances[0]) == (3, 3)


def test_direction_and_height_come_over(valley: Invented, tmp_path: Path) -> None:
    original = read(mission_file(valley))
    # The rotations have no rounding, because the file keeps 4 bytes.
    original = replace(original, neutral=tuple(replace(each, z=2.0, rotation=each.id / 8) for each in original.neutral))
    scenario, numbers = laid_out(original)
    saved(scenario, tmp_path / "turned.aoe2scenario")
    written = read_written(tmp_path / "turned.aoe2scenario")
    assert compare_all(original, written).wrong == []
    assert written.objects[2].z == 2.0
    assert written.objects[2].rotation == 23 / 8
    again = opened(tmp_path / "turned.aoe2scenario")
    assert again.unit_manager.units[1][0].reference_id == numbers[1]


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ({"terrain": b"\2" + bytes(95) + b"\1" * 4}, r"Tile \(0, 0\) is terrain 2, and should be 0"),
        ({"heights": b"\3" + b"\1" * 95 + bytes(4)}, r"Tile \(0, 0\) has height 3, not 1"),
        ({"size": 11}, "is 11 wide"),
        ({"players": ()}, "There are 0 players"),
        ({"layers": b"\xff" * 198 + b"\1\0"}, "second terrain"),
        ({"victory": (1, 10, 0, 0, 0, 0, 1, 4, 900, 9000)}, "The victory is"),
        ({"triggers": 2}, "There are 2 triggers, and should be 1"),
    ],
)
def test_finds_a_changed_map(valley: Invented, tmp_path: Path, change: dict[str, object], problem: str) -> None:
    original, written, _ = _made(valley, tmp_path)
    changed = compare(original, replace(written, **change))
    assert re.search(problem, "\n".join(changed.wrong))


def test_finds_every_changed_object_and_player(valley: Invented, tmp_path: Path) -> None:
    original, written, _ = _made(valley, tmp_path)
    first, *rest = written.objects
    for moved in (
        replace(first, x=4.001),
        replace(first, rotation=1.0),
        replace(first, owner=1),
        replace(first, kind=60),
    ):
        wrong = compare(original, replace(written, objects=(moved, *rest))).wrong
        assert [line.split(" at ")[0] for line in wrong] == [
            "Object 59 of player 0",
            f"1 objects {moved.kind} of player {moved.owner}",
        ]
    you, other = written.players
    changed = replace(you, name="", human=False, civilization="", buildings_of="", age=9, stock=(), population=0)
    changed = replace(changed, without_buildings=(), without_technologies=(), stances=(0,) * 16)
    wrong = compare(original, replace(written, players=(changed, other))).wrong
    assert len([line for line in wrong if line.endswith("is not the original's.")]) == 10


def test_a_unit_switched_off_by_itself_is_wrong(valley: Invented, tmp_path: Path) -> None:
    """The original switches off buildings and ages, and never single units."""
    original, written, _ = _made(valley, tmp_path)
    you, other = written.players
    (wrong,) = compare(original, replace(written, players=(replace(you, without_units=(4,)), other))).wrong
    assert wrong == "Player 1: the list of forbidden units is not the original's."


def test_names_what_belongs_to_nobody_who_plays(valley: Invented, tmp_path: Path) -> None:
    original, written, _ = _made(valley, tmp_path)
    found = compare(replace(original, ownerless=original.neutral[:1]), written)
    assert "object of kind 59 is left out: its owner does not take part" in found.left_out


def test_comfort_gives_people_room_and_can_be_switched_off(valley: Invented, tmp_path: Path) -> None:
    _, written, _ = _made(valley, tmp_path / "with", Comfort(200))
    assert [each.population for each in written.players] == [200, 200]
    _, written, _ = _made(valley, tmp_path / "kept", Comfort(200, {"the-raids-part-one-2": "a reason"}))
    assert [each.population for each in written.players] == [50, 75]
    assert switched_on().population == 200


def test_finds_an_object_that_is_hidden_or_inside(valley: Invented, tmp_path: Path) -> None:
    original, written, _ = _made(valley, tmp_path)
    first, *rest = written.objects
    for changed in (replace(first, state=7), replace(first, inside=1)):
        (wrong,) = compare(original, replace(written, objects=(changed, *rest))).wrong
        assert "1 objects have another state" in wrong


def test_lists_what_nobody_understands(valley: Invented, tmp_path: Path) -> None:
    valley.people[0].off = (3, 17)
    original, written, _ = _made(valley, tmp_path)
    odd = tuple(replace(each, state=7) for each in original.neutral)
    found = compare(replace(original, neutral=odd), written)
    assert found.wrong == []
    assert "player 1: switch 17 is off, and nobody knows what it means" in found.notes
    assert found.substitutes["object of kind 59 and state 7 has the usual state 2: with 7 the game may hide it"] == 2


def test_only_the_first_player_is_a_person(valley: Invented, tmp_path: Path) -> None:
    """One original mission marks three computer players as human. Nobody would play them."""
    valley.people[1].human = True
    original, written, _ = _made(valley, tmp_path, Comfort(200))
    assert [player.human for player in written.players] == [True, False]
    assert [player.population for player in written.players] == [200, 200]
    found = compare(Comfort(200).on_top_of(original, ""), written)
    assert found.wrong == []
    assert "player 2 is a computer player, and not a person: only one person plays" in found.substitutes
    people = tuple(replace(player, human=True) for player in written.players)
    assert compare(original, replace(written, players=people)).wrong


def test_colours_and_allies_come_over(valley: Invented, tmp_path: Path) -> None:
    """Return of Rome has no brown, so player 4 gets a colour that is free."""
    valley.people += [Person("Third", with_allies=True), Person("Fourth")]
    original, written, _ = _made(valley, tmp_path)
    assert [player.colour for player in written.players] == ["blue", "red", "yellow", "purple"]
    assert [player.wins_with_allies for player in written.players] == [False, False, True, False]
    for change in ({"colour": "grey"}, {"wins_with_allies": False}):
        first, second, third, fourth = written.players
        assert compare(original, replace(written, players=(first, second, replace(third, **change), fourth))).wrong


def test_refuses_what_it_cannot_convert(valley: Invented, tmp_path: Path) -> None:
    with pytest.raises(UnreadableError, match="needs a square"):
        _ = _made(replace(valley, neutral=[], size=(10, 11)), tmp_path)
    with pytest.raises(UnreadableError, match="what object 9999 becomes"):
        _ = _made(replace(valley, neutral=[(1, 9999, 1.0, 1.0)]), tmp_path)
    with pytest.raises(UnreadableError, match="civilization 17"):
        _ = _made(replace(valley, people=[Person("A", human=True, civilization=17)]), tmp_path)
    you = valley.people[0]
    wish = (4, 0, -1, (1.0, 2.0, 3.0, 4.0), 0, 0, 20, -1)
    twice = replace(valley, people=[replace(you, wishes=[wish])], neutral=[(20, 59, 1.0, 1.0), (20, 59, 2.0, 2.0)])
    with pytest.raises(UnreadableError, match="number stands twice"):
        _ = _made(twice, tmp_path)
    (tmp_path / "repository" / ".git").mkdir(parents=True)
    with pytest.raises(UnreadableError, match="may not lie in a repository"):
        _ = _made(valley, tmp_path / "repository" / "inside")
    _ = _made(valley, tmp_path)
    with pytest.raises(FileExistsError):
        _ = _made(valley, tmp_path)


def test_refuses_a_damaged_scenario(valley: Invented, tmp_path: Path) -> None:
    _, _, path = _made(valley, tmp_path)
    whole = path.read_bytes()
    for number, broken in enumerate([b"", b"1.58" + whole[4:], whole[:-20], whole[:200] + b"\0" * 50 + whole[250:]]):
        wrong = tmp_path / f"{number}.aoe2scenario"
        _ = wrong.write_bytes(broken)
        with pytest.raises(UnreadableError):
            _ = read_written(wrong)


def test_every_row_of_the_table_has_a_place_or_a_reason() -> None:
    text = files("ror_missions").joinpath("conversion.json").read_text(encoding="utf-8")
    table = cast("dict[str, dict[str, dict[str, object]]]", json.loads(text))
    for row in table["terrain"].values():
        assert set(row) <= {"name", "becomes", "id", "instead"}
        assert row["id"] in range(134)
    for kind, row in table["objects"].items():
        assert set(row) - {"frame", "frames", "spread"} in (
            {"name", "left out"},
            {"name", "becomes", "id"},
            {"name", "becomes", "id", "instead"},
        )
        assert "" not in row.values()
        assert bool(object_change(int(kind))) == ("instead" in row or "left out" in row)
    assert sum("left out" in row for row in table["objects"].values()) == 7


def test_a_thing_that_return_of_rome_has_too_stays_itself() -> None:
    """Berry Bush, House and Town Center have the same number in both games."""
    assert [new_object(kind) for kind in (59, 70, 109)] == [59, 70, 109]


def test_a_discovery_is_no_red_rug() -> None:
    """The object that Return of Rome calls Discovery, 16, draws as a small rug. The Ruins are a clear landmark."""
    assert new_object(10) == 52


def test_dry_shrubs_are_not_green() -> None:
    """Shrub Dry of Return of Rome has the picture of the green one, so the dry kinds looked green."""
    dry, dead, green, jungle = (402, 403, 404, 405), 410, (406, 407, 408, 409), (411, 412, 413, 414)
    assert {new_object(kind) for kind in dry} == {1359}
    assert new_object(dead) == 1365
    assert {new_object(kind) for kind in green} == {1362}
    assert {new_object(kind) for kind in jungle} == {1351}


def test_a_piece_of_path_fills_one_tile() -> None:
    """The paths of Return of Rome are several tiles long, and the pieces of the original one."""
    grey, sandy = (26, 27, 28, 54, 55, 340), (348, 349, 350, 351, 352, 353, 355, 356, 357, 358, 359)
    assert {new_object(kind) for kind in grey + sandy} == {1800}
    assert [{new_direction(kind, 0.0) for kind in family} for family in (grey, sandy)] == [{1}, {0}]


def test_things_on_a_beach_are_driftwood_in_all_its_forms() -> None:
    assert new_object(385) == 2740
    assert [new_direction(385, float(frame)) for frame in (0, 5, 6, 21)] == [0, 5, 0, 3]


def test_a_whale_is_a_big_fish_that_gives_food() -> None:
    """The whale of Return of Rome gives gold, and only to an Oystering Boat. The owner took the marlin (2026-12-27)."""
    assert new_object(370) == 450
    assert "gold" in object_change(370)


def test_rocks_are_those_of_the_beach_and_stay_open() -> None:
    text = files("ror_missions").joinpath("conversion.json").read_text(encoding="utf-8")
    table = cast("dict[str, dict[str, dict[str, object]]]", json.loads(text))["objects"]
    rocks = {int(kind) for kind, row in table.items() if str(row["name"]).startswith("Rock ")}
    assert {new_object(kind) for kind in rocks} == {396}  # Those in the water too.
    assert {pictures(kind) for kind in rocks} == {(0, 1, 2, 3, 4, 5)}
    assert {new_object(416), new_object(417)} == {863}  # Pebbles are small: a heap of small stones.
    text = files("ror_missions").joinpath("footprints.json").read_text(encoding="utf-8")
    footprints = cast("dict[str, dict[str, object]]", json.loads(text))
    assert not {"396", "863"} & set(cast("dict[str, object]", footprints["rome"]["blocks"]))


@pytest.mark.parametrize("mission", [*all_missions(KEPT)], ids=short_name)
def test_no_rock_stands_beside_its_twin(mission: Mission) -> None:
    """The owner, 2026-12-27: "can we just make sure the same one isn't to close to each other?"."""
    original = load(mission)
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    shown = looks(things)
    assert shown == looks(reversed(things))  # Every build picks the same ones.
    spots = list(shown)
    twins = [
        min((math.dist(spot, each) for each in spots if each != spot and shown[each] == shown[spot]), default=99.0)
        for spot in spots
    ]
    # On the fullest maps up to 18 rocks stand within 8 tiles, and there are six pictures.
    assert min(twins, default=99.0) > 2.5
    assert sum(twin < 4 for twin in twins) * 50 <= len(twins)
    if len(spots) > 30:
        assert set(shown.values()) == {0, 1, 2, 3, 4, 5}


def test_the_cracks_of_the_terrain_are_left_out_on_purpose() -> None:
    """The owner saw them in Farming and found them odd (2026-12-26). `compare` counts them as an exception."""
    cracks = (187, 188, 189, 190, 191)
    assert all("the owner" in left_out(kind) for kind in cracks)
    assert [object_change(kind).partition(":")[0] for kind in cracks] == [
        f"Terrain crack {number} is left out" for number in (2, 3, 4, 5, 1)
    ]


@pytest.mark.parametrize(
    "name", ["ascent-of-egypt-3", "glory-of-greece-3", "reign-of-the-hittites-2", "enemies-of-rome-1"]
)
def test_what_blocks_the_way_stands_on_the_grid_in_its_own_square(name: str) -> None:
    """The owner, 2026-12-27: a tree beside the middle of its square blocks up to four, and units get stuck in it."""
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    original = load(mission)
    scenario, numbers = laid_out(original)
    placed = {unit.reference_id: unit for each in scenario.unit_manager.units for unit in each}
    moved, gone = 0, {original.neutral[place].id for place in left_bare(original)}  # Trees on a cliff.
    for thing in [*original.neutral, *(each for player in original.players for each in player.objects)]:
        if thing.id in gone or left_out(thing.kind) or (size := footprint(new_object(thing.kind))) is None:
            continue
        unit = placed[numbers[thing.id]]
        for at, half in ((unit.x, size[0]), (unit.y, size[1])):
            assert (at - half) % 1 == 0, (name, thing)
        if size == (0.5, 0.5):
            assert (int(unit.x), int(unit.y)) == (int(thing.x), int(thing.y))
        moved += (unit.x, unit.y) != (thing.x, thing.y)
    assert moved
