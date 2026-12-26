"""Every way to write formatting that could work in a text of the game, each on a line with a label.

A label holds no tag, so a picture shows by itself what worked: the word looks different and its tag is gone, or the
tag stands there as letters. The colour tags, `<b>`, `<i>`, `<cost>`, `<hp>` and variables are in the texts of the
game's own campaigns. The rest is here to see what the game does with it.
"""

from itertools import chain

COLOURS = ("BLUE", "RED", "GREEN", "YELLOW", "ORANGE", "PURPLE", "AQUA", "GREY")
LETTERS = "Ōkuni ō ū é è ç ñ ß Æ Ἀ Ж 大国主"
MARKS = "“double” \u2018single\u2019 \"straight\" 'straight' \u2013 — … \u00d7 ½ °"
STEP = 50  # A ruler shows its length each so many letters.
VARIABLE, VARIABLE_VALUE = "Canticle", 7


def _colours() -> list[str]:
    lines = [
        f"C{number} {name.lower()}: before <{name}>coloured words<DEFAULT> after"
        for number, name in enumerate(COLOURS, start=1)
    ]
    return [
        *lines,
        "C9 small letters: before <red>coloured words<default> after",
        "C10 other names: <TEAL>teal <CYAN>cyan <WHITE>white <GRAY>gray <PINK>pink<DEFAULT>",
    ]


# The groups of one sheet, by their letter. A trigger shows one group at a time.
GROUPS: dict[str, list[str]] = {
    "P": ["P1 plain: the quick brown fox jumps over a lazy dog 0123456789"],
    "C": _colours(),
    "S": [
        "S1 bold: before <b>bold words</b> after",
        "S2 italic: before <i>slanted words</i> after",
        "S3 both: <b><i>bold and slanted</i></b> after",
        "S4 underline: <u>under words</u> after",
        "S5 colour and bold: <RED><b>red bold</b><DEFAULT> after",
        "S6 not closed: before <b>is the rest bold",
    ],
    "N": [
        "N1 line feed: before\nafter",
        "N2 backslash n: before\\nafter",
        "N3 return: before\rafter",
        "N4 br tag: before<br>after",
        "N5 empty line below:\n\nN5 empty line above",
        "N6 spaces:        eight spaces before this",
        "N7 tab:\ttab before this",
    ],
    "L": [
        "L1 bullets:\n• one\n• two",
        "L2 dashes:\n- one\n- two",
        "L3 plus signs:\n+ one\n+ two",
        "L4 stars:\n* one\n* two",
        "L5 numbers:\n1. one\n2. two",
        "L6 indented:\n    • four spaces before the dot",
    ],
    "M": [
        "M1 markdown bold: **two stars** __two lines__",
        "M2 markdown italic: *one star* _one line_",
        "M3 markdown heading:\n# one hash\n## two hashes",
        "M4 markdown link and code: [link words](https://example.org) `code words`",
    ],
    "H": [
        "H1 paragraph: <p>in a paragraph</p> after",
        'H2 font: <font color="red">font words</font> after',
        "H3 hex colour: <#ff0000>hex words<DEFAULT> <color=red>equals words</color>",
        "H4 entities: &amp; &lt; &gt; &nbsp; &quot;",
        "H5 unknown tag: before <canticle> after",
    ],
    "I": [
        "I1 tags of unit pages: <cost> <hp> <attack> <armor> <piercearmor> <range> <garrison>",
        "I2 guesses: <food> <wood> <gold> <stone> <population> <icon>",
        "I3 symbols: ★ ☆ ✓ ✔ → ♥ ⚔ ⚠ ● ■ ▲ 🙂",
        "I4 private glyphs: \ue000 \ue001 \uf000",
    ],
    "V": [
        f"V1 by name: <{VARIABLE}> is {VARIABLE_VALUE}",
        f"V2 by number: <Variable 0> is {VARIABLE_VALUE}",
        "V3 of a player: <Food, 1> food, <Relics Captured, 1> relics",
        "V4 printf and braces: %d %s {0} $1",
    ],
    "E": [f"E1 letters: {LETTERS}", f"E2 marks: {MARKS}"],
}


def group(letter: str) -> str:
    """Give the lines of one group as one text."""
    return "\n".join(GROUPS[letter])


def ruler(length: int, label: str = "R") -> str:
    """Make one line without a break, which says after each 50 letters how long it is up to there."""
    first = f"{label} ruler: "
    parts = [f"{first if end == STEP else '':<{STEP - 6}}{end:04}| " for end in range(STEP, length + 1, STEP)]
    return "".join(part.replace("  ", " .") for part in parts)


def tall(lines: int) -> str:
    """Make many short lines, to see where a text is cut or scrolls."""
    return "\n".join(f"T{number:02} line of a tall text" for number in range(1, lines + 1))


def sheet(lines: int = 40, length: int = 1000) -> str:
    """Give all groups, then many lines and one long line, for a place that holds a long text."""
    return "\n".join([*chain.from_iterable(GROUPS.values()), tall(lines), ruler(length)])


def coloured_first(colour: str, place: str) -> str:
    """Start a text with a colour tag, as the game's effects want it, and see how far the colour goes."""
    return (
        f"<{colour}>F1 {place}: the text starts with a {colour.lower()} tag\n"
        + "F2 second line, no tag: is it coloured too?\n"
        + "F3 then <GREEN>a green word<DEFAULT> and after it"
    )
