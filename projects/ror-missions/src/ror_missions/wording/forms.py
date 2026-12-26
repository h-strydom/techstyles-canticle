"""Every way to write formatting that could work in a text of the game, each on a line with a label.

A label holds no tag, so a picture shows by itself what worked: the word looks different and its tag is gone, or the
tag stands there as letters.

One bad tag could spoil everything behind it. So the forms are in three kinds, and each kind gets a scenario of its
own: CLEAN holds closed tags that the game's own texts use, a coloured text starts with a colour tag, and RISKY holds
what is invented or not closed.
"""

from itertools import chain

COLOURS = ("BLUE", "RED", "GREEN", "YELLOW", "ORANGE", "PURPLE", "AQUA", "GREY")
LETTERS = "ō é Ō ū è ç ñ ß Æ, other scripts: Ж Ἀ 大国主"
MARKS = "“double” \u2018single\u2019 \"straight\" 'straight' \u2013 — … \u00d7 ½ °"
STEP = 50  # A ruler shows its length each so many letters.
VARIABLE, VARIABLE_VALUE = "Canticle", 7


def _colours() -> list[str]:
    return [
        f"C{number} {name.lower()}: before <{name}>coloured words<DEFAULT> after"
        for number, name in enumerate(COLOURS, start=1)
    ]


# The groups by their letter. A trigger shows one group at a time.
CLEAN: dict[str, list[str]] = {
    "C": _colours(),
    "S": [
        "S1 bold: before <b>bold words</b> after",
        "S2 italic: before <i>slanted words</i> after",
        "S3 both: <b><i>bold and slanted</i></b> after",
        "S4 colour and bold: <RED><b>red bold</b><DEFAULT> after",
    ],
    "N": [
        "N1 line feed: before\nafter",
        "N2 backslash n: before\\nafter",
        "N3 empty line below:\n\nN3 empty line above",
        "N4 spaces:        eight spaces before this",
        "N5 tab:\ttab before this",
    ],
    "L": [
        "L1 plus signs:\n+ one\n+ two",
        "L2 dashes:\n- one\n- two",
        "L3 bullets:\n• one\n• two",
        "L4 numbers:\n1. one\n2. two",
        "L5 indented:\n    • four spaces before the dot",
    ],
    "V": [f"V1 variable: <{VARIABLE}> is {VARIABLE_VALUE}"],
    "E": [f"E1 letters: {LETTERS}", f"E2 marks: {MARKS}"],
}
# The unclosed tags come last, so that they cannot spoil what stands before them.
RISKY: dict[str, list[str]] = {
    "M": [
        "M1 markdown bold: **two stars** __two lines__",
        "M2 markdown italic: *one star* _one line_",
        "M3 markdown heading:\n# one hash\n## two hashes",
        "M4 markdown link and code: [link words](https://example.org) `code words`\n* star list",
    ],
    "H": [
        "H1 paragraph and break: <p>in a paragraph</p> before<br>after <u>under words</u>",
        'H2 font: <font color="red">font words</font> after',
        "H3 hex colour: <#ff0000>hex words<DEFAULT> <color=red>equals words</color>",
        "H4 entities: &amp; &lt; &gt; &nbsp; &quot;",
        "H5 unknown tag: before <canticle> after",
        "H6 other colour names: <TEAL>teal <WHITE>white <GRAY>gray<DEFAULT> <red>small letters<default>",
        "H7 return: before\rafter",
    ],
    "I": [
        "I1 tags of unit pages: <cost> <hp> <attack> <armor> <piercearmor> <range> <garrison>",
        "I2 guesses: <food> <wood> <gold> <stone> <population> <icon>",
        "I3 symbols: ★ ☆ ✓ ✔ → ♥ ⚔ ⚠ ● ■ ▲ 🙂",
        "I4 private glyphs: \ue000 \ue001 \uf000",
        "I5 other variables: <Variable 0> <Food, 1> <Relics Captured, 1> %d %s {0}",
    ],
    "U": [
        "U1 angle not closed: before <b after",
        "U2 bold not closed: before <b>is the rest bold",
        "U3 italic not closed: before <i>is the rest slanted",
    ],
}


def group(letter: str) -> str:
    """Give the lines of one group as one text."""
    return "\n".join((CLEAN | RISKY)[letter])


def ruler(length: int, label: str = "R") -> str:
    """Make one line without a break, which says after each 50 letters how long it is up to there."""
    first = f"{label} ruler: "
    parts = [f"{first if end == STEP else '':<{STEP - 6}}{end:04}| " for end in range(STEP, length + 1, STEP)]
    return "".join(part.replace("  ", " .") for part in parts)


def story(length: int) -> str:
    """Make a text like the intro of one of our missions: a title, paragraphs, and the objectives as a list.

    It is exactly `length` letters long, and says in brackets how far one has read.
    """
    head = f"A story of {length} letters\n\n"
    tail = f"\n\nObjective:\n• Read up to the last line\n• The last number is [{length:04}]"
    room = length - len(head) - len(tail)
    chunks: list[str] = []
    for number in range(1, room // STEP + 2):
        end = "\n\n" if number % 8 == 0 else " "
        words = "the army marches on and the tents come down again"[: STEP - 6 - len(end)]
        chunks.append(f"{words}[{len(head) + number * STEP:04}]{end}")
    return head + "".join(chunks)[:room] + tail


def tall(lines: int) -> str:
    """Make many short lines, to see where a text is cut or scrolls."""
    return "\n".join(f"T{number:02} line of a tall text" for number in range(1, lines + 1))


def clean_sheet(lines: int = 40, length: int = 1000) -> str:
    """Give all clean groups, then many lines and one long line, for a place that holds a long text."""
    return "\n".join([*chain.from_iterable(CLEAN.values()), tall(lines), ruler(length)])


def risky_sheet() -> str:
    """Give all risky groups, the unclosed tags last."""
    return "\n".join(chain.from_iterable(RISKY.values()))


def coloured_first(colour: str, place: str) -> str:
    """Start a text with a colour tag, as the game's effects want it, and see how far the colour goes."""
    return (
        f"<{colour}>F1 {place}: the text starts with a {colour.lower()} tag\n"
        + "F2 second line, no tag: is it coloured too?\n"
        + "F3 then <GREEN>a green word<DEFAULT> and after it"
    )
