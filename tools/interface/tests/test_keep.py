from pathlib import Path

from PIL import Image

from interface_art.keep import PICTURES, main

NOT_ON_WINDOWS = set('<>:"|?*')  # No file name there has one of them.


def _installation(folder: Path) -> Path:
    for picture in PICTURES.values():
        source = folder / picture.source.replace("*", "icon.DDS")
        source.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGBA", (picture.size * 2, picture.size), "red").save(source.with_suffix(".png"))
        if source.suffix != ".png":
            _ = source.with_suffix(".png").replace(source)
    assert not [path.name for path in folder.rglob("*") if NOT_ON_WINDOWS & set(path.name)]
    return folder


def test_each_picture_is_copied_and_shrunk(tmp_path: Path) -> None:
    main([str(_installation(tmp_path / "game")), str(tmp_path / "art")])
    for name, picture in PICTURES.items():
        with Image.open(tmp_path / "art" / f"{name}.webp") as image:
            assert max(image.size) <= picture.size
