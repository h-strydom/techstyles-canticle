from pathlib import Path

from PIL import Image

from crucible.maps.__main__ import main


def _size(png: Path) -> tuple[int, int]:
    with Image.open(png) as image:
        assert image.format == "PNG"
        return image.size


def test_one_command_draws_many_maps_into_one_picture(tmp_path: Path) -> None:
    file = tmp_path / "sheet.png"
    assert main([str(file), "--count", "2", "--players", "3"]) == 0
    width, height = _size(file)
    assert width > 2 * 400
    assert height > 3 * 400


def test_the_kind_and_the_dials_can_be_chosen(tmp_path: Path) -> None:
    one, other = tmp_path / "one.png", tmp_path / "other.png"
    for file, ways in ((one, "1"), (other, "3")):
        assert main([str(file), "--kind", "black-forest", "--count", "1", "--dial", f"ways={ways}"]) == 0
    assert one.read_bytes() != other.read_bytes()


def test_without_a_map_there_is_no_picture(tmp_path: Path) -> None:
    file = tmp_path / "none.png"
    assert main([str(file), "--count", "0"]) == 1
    assert not file.exists()
