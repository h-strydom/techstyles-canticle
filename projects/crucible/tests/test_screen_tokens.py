"""A name that a style sheet uses is one that some style sheet or screen gives a value.

One that is not leaves the rule without a value, and the browser says nothing: a picture then takes its own size.
"""

import re
from pathlib import Path

TOP = Path(__file__).parents[3]
SOURCES = (TOP / "projects" / "crucible" / "screens" / "src", TOP / "tools" / "interface" / "src")


def test_every_name_that_a_style_uses_is_given_a_value() -> None:
    files = [each for folder in SOURCES for kind in ("*.css", "*.tsx") for each in folder.rglob(kind)]
    text = "\n".join(each.read_text(encoding="utf-8") for each in files)

    used = set(re.findall(r"var\((--[\w-]+)\)", text))  # with a second value in it, it has one anyway
    given = set(re.findall(r"""(--[\w-]+)["']?(?:\s+as\s+string\])?\]?\s*:""", text))

    assert used
    assert used - given == set()
