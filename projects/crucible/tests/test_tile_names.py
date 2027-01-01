"""A name on a tile is never cut: it has the whole width of the text of its tile, and every name of the data fits it.

The widths are those of the screens, measured in a browser at 1280 and 1920, and the letters are the screens' own.
"""

import re
from io import BytesIO
from pathlib import Path

import pytest
from PIL import ImageFont, features

from crucible.civs.origins import origins
from crucible.melee import glory, items

TOP = Path(__file__).parents[3]
LETTERS = TOP / "borrowed" / "tex-gyre-pagella"
STYLES = (TOP / "projects" / "crucible" / "screens" / "src", TOP / "tools" / "interface" / "src")
# The size of the text at both widths of the screen, with the room of the text of a ware and of a tile with a picture.
SIZES = {1280: (13.0, 129, 81), 1920: (19.2, 203, 123)}


def _width(name: str, weight: str, size: float) -> float:
    letters = BytesIO((LETTERS / f"texgyrepagella-{weight}.otf").read_bytes())  # so that the check sees what it reads
    return ImageFont.truetype(letters, size).getlength(name)


def _rules(selector: str) -> str:
    """Give all that the style sheets say under a selector that ends like this."""
    text = "\n".join(each.read_text(encoding="utf-8") for folder in STYLES for each in folder.rglob("*.css"))
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    blocks: list[tuple[str, str]] = re.findall(r"([^{}]+)\{([^{}]*)\}", text)
    return "".join(body for heads, body in blocks if any(h.strip().endswith(selector) for h in heads.split(",")))


# A browser moves some letters closer together. Without this library, which Pillow lacks on Windows, they stay apart.
@pytest.mark.skipif(not features.check("raqm"), reason="Nothing here sets letters as a browser does.")
@pytest.mark.parametrize("screen", SIZES)
def test_every_name_in_the_data_fits_its_tile(screen: int) -> None:
    size, ware, tile = SIZES[screen]

    wares = [each.name for each in (*glory.upgrades().values(), *items.load().items)]
    assert not [name for name in wares if _width(name, "bold", size) > ware]
    assert not [name for name in origins() if _width(name, "regular", size) > tile]


def test_the_name_of_a_ware_has_the_whole_width_of_its_text_and_is_not_cut() -> None:
    name = _rules(".ware b")

    assert re.search(r"grid-column:\s*2\s*/\s*-1", name)
    assert "ellipsis" not in name
    assert "nowrap" not in name


def test_a_crown_upgrade_of_a_run_has_the_whole_width_of_its_dialog() -> None:
    # "All In: x2 pay, one difficulty higher (1)" is longer than half of the dialog, and a button does not wrap.
    assert re.search(r"grid-template-columns:\s*minmax\(0, 1fr\);", _rules(".run-crowns"))
