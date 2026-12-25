"""Reading a game, the JSON form, the comparison, and the command."""

import json
from pathlib import Path

import invented_files as f
import pytest

from techtree import game_data
from techtree.command import main
from techtree.game_data import read
from techtree.tree import BUILDING, UNIT, Place, Tree, UnreadableError, load
from techtree.witness import compare, pages_of_the_game, public_data


@pytest.fixture
def game(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    def parsed(_: str) -> object:
        return f.data()

    monkeypatch.setattr("techtree.game_data.DatFile.parse", parsed)
    return f.installation(tmp_path / "game")


def test_the_reader_gives_names_and_leaves_out_what_nobody_has(game: Path) -> None:
    tree = read(game, "aoe2-de")
    assert list(tree.peoples) == ["Ones", "Two"]  # The second one has no text.
    assert tree.peoples["Two"].inside == "Two-CIV"
    assert [age.name for age in tree.ages] == ["Dark", "Dawn", "Day", "Dusk"]
    assert f.HIDDEN not in tree.things
    hall = tree.things[f.HALL]
    assert (hall.name, hall.group, hall.places) == ("Hall", BUILDING, (Place(game_data.BUILDER, 30),))
    assert hall.cost == {0: 50}  # Room for people is not paid.
    assert tree.things[f.WALL].group == UNIT
    assert tree.things[game_data.BUILDER].builds == (f.TRAP,)
    assert not tree.peoples["Two"].changes[f.HALL].on
    assert f.PAINT in tree.technologies
    assert 0 not in tree.technologies


def test_a_tree_comes_back_from_its_file(tree: Tree, game: Path, tmp_path: Path) -> None:
    for each in (tree, read(game, "return-of-rome")):
        path = tmp_path / "new" / "tree.json"
        each.save(path)
        assert load(path) == each


@pytest.mark.parametrize("text", ["", "[]", '{"form": 1}', '{"form": 0}'])
def test_a_damaged_tree_is_refused(tmp_path: Path, text: str) -> None:
    path = tmp_path / "tree.json"
    _ = path.write_text(text)
    with pytest.raises(UnreadableError):
        _ = load(path)


def test_a_missing_game_is_refused(tmp_path: Path) -> None:
    with pytest.raises(UnreadableError, match="Cannot read aoe2-de"):
        _ = read(tmp_path, "aoe2-de")


def test_the_pages_of_the_game_are_compared(game: Path) -> None:
    tree = read(game, "aoe2-de")
    found = {(each.name, each.we_have): each.peoples for each in compare(tree, pages_of_the_game(game, tree))}
    assert found == {
        ("Paint", True): ("Ones",),
        ("Paint", False): ("Two",),
        ("Hall", False): ("Two",),
        ("unknown", False): ("Ones",),
    }
    (game / game_data.DATA / "CivTechTrees" / "TWO.json").unlink()
    with pytest.raises(UnreadableError):
        _ = pages_of_the_game(game, tree)


def test_public_data_is_compared(tree: Tree, tmp_path: Path) -> None:
    path = tmp_path / "data.json"
    reds = {"Building": [20], "Unit": [30], "Tech": [60, 63]}
    _ = path.write_text(json.dumps({"civs": {"Reds": reds, "Yellows": {"Building": [40], "Unit": [], "Tech": [61]}}}))
    found = [(each.what, each.number, each.we_have) for each in compare(tree, public_data(path))]
    assert found == [("technology", 61, True), ("technology", 63, False), ("thing", 40, True)]
    _ = path.write_text("{}")
    with pytest.raises(UnreadableError):
        _ = public_data(path)


def _run(folder: Path, *arguments: str) -> int:
    return main(["--data", str(folder), *arguments])


def test_make_and_compare(game: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _run(tmp_path, "make", str(game)) == 0
    public = tmp_path / "public.json"
    _ = public.write_text(json.dumps({"civs": {"Two": {"Building": [], "Unit": [], "Tech": []}}}))
    assert _run(tmp_path, "compare", str(game), "--public", str(public)) == 0
    printed = capsys.readouterr().out
    assert "2 civilizations" in printed
    assert "Paint, the data has it, the list not: Ones" in printed
    assert "says nothing about: Ones" in printed


@pytest.fixture
def folder(tree: Tree, tmp_path: Path) -> Path:
    tree.save(tmp_path / "aoe2-de.json")
    return tmp_path


@pytest.mark.parametrize(
    ("arguments", "code", "expected"),
    [
        (["reach", "reds"], 0, "Up to the Third Age:"),
        (["reach", "nobody"], 0, "only one of: Left Hand, Right Hand"),
        (["reach", "Reds", "--off", "Shed", "--off", "Range"], 0, "Up to the First Age:"),
        (["reach", "Reds", "--nomad", "--ally", "Greens"], 0, "Fort"),
        (["reach", "Reds", "--age", "2", "--finished", "--standing", "Fort"], 0, "Oath"),
        (["trunks", "Reds"], 0, "Fort:\n  people, ships, walls and towers: Guard"),
        (["forbid", "Reds", "Slinger", "Thrower"], 0, "Range (thing:20, thing:21). With it falls:"),
        (["forbid", "Reds", "Slings"], 0, "Slings (technology:60). With it falls:"),
        (["forbid", "Reds", "Closing"], 0, "Closing (technology:65). With it falls:\n  nothing else"),
        (["forbid", "Reds", "First Age"], 0, "start with it"),
        (["check", "Reds", "--off", "Slinger", "--off", "Thrower"], 1, "REFUSED (twigs)"),
        (["check", "Reds", "--off", "Range", "--off", "Slinger"], 0, "note (nothing)"),
        (["way", "Reds", "Thrower"], 0, "445 food, 90 wood. Not before 129 seconds"),
        (["way", "Reds", "Grain"], 0, "Grain, free at the Shed, nothing"),
        (["way", "Reds", "Left Hand"], 1, "There is no way."),
    ],
)
def test_the_command(
    folder: Path, capsys: pytest.CaptureFixture[str], arguments: list[str], code: int, expected: str
) -> None:
    assert _run(folder, *arguments) == code
    assert expected in capsys.readouterr().out


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        (["reach", "Yellows"], "no civilization Yellows"),
        (["reach", "Reds", "--off", "Zeppelin"], "nothing called Zeppelin"),
        (["reach", "Reds", "--age", "7"], "the ages 0 to 2"),
        (["--game", "return-of-rome", "reach", "Reds"], "techtree make"),
    ],
)
def test_a_wrong_question(
    folder: Path, capsys: pytest.CaptureFixture[str], arguments: list[str], expected: str
) -> None:
    assert _run(folder, *arguments) == 2
    assert expected in capsys.readouterr().err
